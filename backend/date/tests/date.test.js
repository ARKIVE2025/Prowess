"use strict";
const { test } = require("node:test");
const assert = require("node:assert/strict");
const {
  validatePayload,
  validateReply,
  createRateLimiter,
  createHandler
} = require("../functions/lib/date");

const GOOD_BODY = {
  cardId: "sophia",
  topic: "What would you say is your best quality when it comes to dating?",
  playerText: "I actually listen. And I plan a second date before the first one ends if it's going well.",
  history: [{ who: "her", text: "So tell me about yourself." }],
  attraction: 0
};

function mockRes() {
  return {
    statusCode: null,
    headers: {},
    body: null,
    status(code) { this.statusCode = code; return this; },
    set(k, v) { this.headers[k] = v; return this; },
    json(b) { this.body = b; return this; },
    send(b) { this.body = b; return this; }
  };
}

function mockReq(body, headers = {}) {
  return {
    method: "POST",
    headers: { origin: "https://arkive2025.github.io", "content-type": "application/json", ...headers },
    body,
    ip: "203.0.113.7"
  };
}

function groqOk(payload) {
  return async () => ({
    ok: true,
    status: 200,
    json: async () => ({ choices: [{ message: { content: JSON.stringify(payload) } }] }),
    text: async () => ""
  });
}

test("validatePayload accepts the proof payload", () => {
  const r = validatePayload(GOOD_BODY);
  assert.equal(r.ok, true);
  assert.equal(r.value.persona.name, "Sophia");
});

test("validatePayload rejects unknown cards, bad topics, extra fields, long text", () => {
  assert.equal(validatePayload({ ...GOOD_BODY, cardId: "emily" }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, topic: "Where do you live?" }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, admin: true }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, playerText: "x".repeat(501) }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, playerText: "  " }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, history: [{ who: "dealer", text: "hi" }] }).ok, false);
});

test("validateReply strips emoji instead of rejecting the reply", () => {
  const out = validateReply('{"reply":"I love that answer 🔥 truly.","delta":30}');
  assert.equal(out.reply, "I love that answer truly.");
  assert.equal(out.delta, 30);
  assert.equal(validateReply('{"reply":"🔥🔥","delta":30}'), null);
});

test("handler retries once on a bad reply, then succeeds", async () => {
  let calls = 0;
  const flaky = async () => {
    calls++;
    if (calls === 1) return { ok: true, status: 200, text: async () => "", json: async () => ({ choices: [{ message: { content: "not json at all" } }] }) };
    return { ok: true, status: 200, text: async () => "", json: async () => ({ choices: [{ message: { content: JSON.stringify({ reply: "Second try worked.", delta: 22 }) } }] }) };
  };
  const handler = createHandler({ getApiKey: () => "k", fetchImpl: flaky });
  const res = mockRes();
  await handler(mockReq(GOOD_BODY), res);
  assert.equal(calls, 2);
  assert.equal(res.statusCode, 200);
  assert.equal(res.body.reply, "Second try worked.");
});

test("validateReply parses JSON, clamps delta, rejects junk", () => {
  assert.deepEqual(
    validateReply('{"reply":"I love that answer.","delta":44}'),
    { reply: "I love that answer.", delta: 44 }
  );
  assert.equal(validateReply('{"reply":"Wow.","delta":999}').delta, 50);
  assert.equal(validateReply('{"reply":"No.","delta":-999}').delta, -20);
  assert.deepEqual(validateReply('{"reply":"Great 😍","delta":10}'), { reply: "Great", delta: 10 });
  assert.equal(validateReply("not json at all"), null);
  assert.equal(validateReply('{"delta":10}'), null);
  const wrapped = validateReply('Sure! {"reply":"Fenced but parseable.","delta":5} done');
  assert.equal(wrapped.reply, "Fenced but parseable.");
});

test("rate limiter brakes per-IP, global, and daily", () => {
  let now = 1700000000000;
  const allow = createRateLimiter({ perIpPerMinute: 2, globalPerMinute: 3, dailyCap: 4, now: () => now });
  assert.equal(allow("1.1.1.1"), true);
  assert.equal(allow("1.1.1.1"), true);
  assert.equal(allow("1.1.1.1"), false); // per-IP
  assert.equal(allow("2.2.2.2"), true);
  assert.equal(allow("3.3.3.3"), false); // global per-minute
  now += 61000;
  assert.equal(allow("3.3.3.3"), true);  // new minute
  assert.equal(allow("4.4.4.4"), false); // daily cap (4 reached)
});

test("handler: happy path returns reply + clamped delta", async () => {
  const handler = createHandler({
    getApiKey: () => "test-key",
    fetchImpl: groqOk({ reply: "Okay, that got my attention.", delta: 87 })
  });
  const res = mockRes();
  await handler(mockReq(GOOD_BODY), res);
  assert.equal(res.statusCode, 200);
  assert.deepEqual(res.body, { reply: "Okay, that got my attention.", delta: 50 });
});

test("handler: foreign origin is refused before anything else", async () => {
  const handler = createHandler({ getApiKey: () => "k", fetchImpl: groqOk({ reply: "x", delta: 1 }) });
  const res = mockRes();
  await handler(mockReq(GOOD_BODY, { origin: "https://evil.example" }), res);
  assert.equal(res.statusCode, 403);
  assert.equal(res.body.error, "forbidden_origin");
});

test("handler: upstream failure and bad model output become date_unavailable", async () => {
  const h1 = createHandler({
    getApiKey: () => "k",
    fetchImpl: async () => ({ ok: false, status: 500, text: async () => "boom", json: async () => ({}) })
  });
  const r1 = mockRes();
  await h1(mockReq(GOOD_BODY), r1);
  assert.equal(r1.statusCode, 502);
  assert.equal(r1.body.error, "date_unavailable");

  const h2 = createHandler({
    getApiKey: () => "k",
    fetchImpl: groqOk({ nope: true })
  });
  const r2 = mockRes();
  await h2(mockReq(GOOD_BODY), r2);
  assert.equal(r2.statusCode, 502);
});

test("handler: missing key is a clean 503, bad payload a 400", async () => {
  const h = createHandler({ getApiKey: () => "", fetchImpl: groqOk({ reply: "x", delta: 1 }) });
  const r1 = mockRes();
  await h(mockReq(GOOD_BODY), r1);
  assert.equal(r1.statusCode, 503);
  const r2 = mockRes();
  await h(mockReq({ ...GOOD_BODY, cardId: "diego" }), r2);
  assert.equal(r2.statusCode, 400);
  assert.equal(r2.body.error, "unknown_card");
});

/* ---- v2: whole cast at Levels 2/3, legacy Level 1 preserved ---- */

const KING_L2 = {
  cardId: "kenji",
  level: 2,
  topic: "What pattern from your past are you done repeating?",
  playerText: "Chasing people who go quiet instead of saying what they need.",
  history: [
    { who: "date", text: "Say it plainly." },
    { who: "player", text: "I will." }
  ],
  attraction: 40
};

const DOOR_RENDERED =
  "You told the Dealer you are Christian and faith is central. " +
  "What does faith look like in your daily life — not just on the holy day?";

test("v2: King persona accepted at Level 2 with date/player history", async () => {
  const r = validatePayload(KING_L2);
  assert.equal(r.ok, true);
  assert.equal(r.value.persona.name, "Kenji");
  assert.equal(r.value.level, 2);

  const handler = createHandler({
    getApiKey: () => "test-key",
    fetchImpl: groqOk({ reply: "Plainly said. I respect that.", delta: 50 })
  });
  const res = mockRes();
  await handler(mockReq(KING_L2), res);
  assert.equal(res.statusCode, 200);
  assert.equal(res.body.delta, 20); // Level 2 clamp, not the legacy +50
});

test("v2: Level 2 {door} topic accepted in rendered form, suffix and all", () => {
  assert.equal(validatePayload({ ...KING_L2, cardId: "grace", topic: DOOR_RENDERED }).ok, true);
  assert.equal(
    validatePayload({ ...KING_L2, cardId: "grace", topic: DOOR_RENDERED + " Mine is Christian — I don't hide it." }).ok,
    true
  );
  // The same rendered question is not a Level 3 topic.
  assert.equal(validatePayload({ ...KING_L2, level: 3, topic: DOOR_RENDERED }).ok, false);
});

test("v2: Level 3 topics accepted at 3, refused at 2 (and vice versa)", () => {
  const commitPlain = "I lose my job. Or I get sick. Six hard months where I can't carry my half. Who are you then?";
  assert.equal(validatePayload({ ...KING_L2, level: 3, topic: commitPlain }).ok, true);
  assert.equal(validatePayload({ ...KING_L2, level: 2, topic: commitPlain }).ok, false);
  // {why} template in its rendered form
  const whyRendered = "You chose me out of five cards. We're solid — and somebody from your past slides back in, interested. What happens?";
  assert.equal(validatePayload({ ...KING_L2, level: 3, topic: whyRendered }).ok, true);
  assert.equal(validatePayload({ ...KING_L2, level: 2, topic: whyRendered }).ok, false);
});

test("v2: per-level clamps — Level 2 -15..+20, Level 3 -20..+20", async () => {
  async function run(body, delta) {
    const handler = createHandler({
      getApiKey: () => "k",
      fetchImpl: groqOk({ reply: "Noted.", delta })
    });
    const res = mockRes();
    await handler(mockReq(body), res);
    assert.equal(res.statusCode, 200);
    return res.body.delta;
  }
  assert.equal(await run(KING_L2, 50), 20);
  assert.equal(await run(KING_L2, -50), -15);
  assert.equal(await run({ ...KING_L2, level: 3, topic: "Your family loves you — and has opinions about us. Where's the line when they push?" }, 50), 20);
  assert.equal(await run({ ...KING_L2, level: 3, topic: "Your family loves you — and has opinions about us. Where's the line when they push?" }, -50), -20);
});

test("v2: Ace cards are refused like unknown cards, on both paths", () => {
  for (const ace of ["vivienne", "julian"]) {
    const r = validatePayload({ ...KING_L2, cardId: ace });
    assert.equal(r.ok, false);
    assert.equal(r.error, "unknown_card");
    const legacy = validatePayload({ ...GOOD_BODY, cardId: ace });
    assert.equal(legacy.ok, false);
    assert.equal(legacy.error, "unknown_card");
  }
});

test("v2: legacy path is Sophia-only; level must be 2 or 3 when sent", () => {
  // A Level 1 MEET topic is not a Level 2 topic, even for Sophia.
  assert.equal(validatePayload({ ...GOOD_BODY, level: 2 }).ok, false);
  // Explicit level 1 / out-of-range levels are refused.
  assert.equal(validatePayload({ ...GOOD_BODY, level: 1 }).ok, false);
  assert.equal(validatePayload({ ...GOOD_BODY, level: 4 }).ok, false);
  // Legacy history values still work on the new path.
  assert.equal(
    validatePayload({ ...KING_L2, history: [{ who: "her", text: "Earlier." }, { who: "you", text: "Mm." }] }).ok,
    true
  );
});

test("v2: off-template topics are refused at Levels 2 and 3", () => {
  assert.equal(validatePayload({ ...KING_L2, topic: "Where do you live?" }).ok, false);
  assert.equal(validatePayload({ ...KING_L2, level: 3, topic: "Where do you live?" }).ok, false);
  assert.equal(validatePayload({ ...KING_L2, topic: "What does faith look like in your daily life?" }).ok, false);
});

test("v2: system prompt is built from the persona, gender included", () => {
  const { systemPromptFor } = require("../functions/lib/date");
  const king = validatePayload(KING_L2);
  const kp = systemPromptFor(king.value);
  assert.match(kp, /You are Kenji, a man on a date/);
  assert.match(kp, /woman across the table/);
  assert.match(kp, /CONNECT/);
  const queen = validatePayload({ ...KING_L2, cardId: "priya" });
  const qp = systemPromptFor(queen.value);
  assert.match(qp, /You are Priya, a woman on a date/);
  assert.match(qp, /man across the table/);
  // Legacy path keeps the original Sophia prompt word for word.
  const legacy = validatePayload(GOOD_BODY);
  assert.equal(systemPromptFor(legacy.value), require("../functions/lib/date").SYSTEM_PROMPT);
});
