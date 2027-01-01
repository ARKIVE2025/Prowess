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
