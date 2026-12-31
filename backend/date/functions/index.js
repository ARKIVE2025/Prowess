"use strict";
const { onRequest } = require("firebase-functions/v2/https");
const { defineSecret } = require("firebase-functions/params");
const { createHandler } = require("./lib/date");

const GROQ_API_KEY = defineSecret("GROQ_API_KEY");

exports.prowessDate = onRequest(
  {
    region: "us-central1",
    secrets: [GROQ_API_KEY],
    timeoutSeconds: 15,
    memory: "256MiB",
    maxInstances: 2
  },
  createHandler({ getApiKey: () => GROQ_API_KEY.value() })
);
