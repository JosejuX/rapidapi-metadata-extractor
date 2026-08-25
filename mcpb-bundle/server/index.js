#!/usr/bin/env node
"use strict";

const spawn = require("cross-spawn");

const RAPIDAPI_HOST = "web-metadata-and-contact-extractor.p.rapidapi.com";
const apiKey = process.env.RAPIDAPI_KEY;

if (!apiKey) {
  console.error("Missing RAPIDAPI_KEY. Set it in the extension's configuration.");
  process.exit(1);
}

const child = spawn(
  "npx",
  [
    "-y",
    "mcp-remote",
    "https://mcp.rapidapi.com",
    "--header",
    `x-api-host: ${RAPIDAPI_HOST}`,
    "--header",
    `x-api-key: ${apiKey}`,
  ],
  { stdio: "inherit" }
);

child.on("exit", (code) => process.exit(code === null ? 1 : code));
child.on("error", (err) => {
  console.error("Failed to start mcp-remote:", err);
  process.exit(1);
});
