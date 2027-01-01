import assert from "node:assert/strict";
import test from "node:test";
import worker from "../worker.js";

const origin = "https://website.example";
const booking = { Name: "Sam", Email: "sam@example.org", Event: "Summer fête", Venue: "Park" };

function submit(env, fields = {}, source = origin) {
  const body = JSON.stringify({ ...booking, ...fields });
  return worker.fetch(new Request(origin + "/api/band", {
    method: "POST",
    headers: {
      Origin: source,
      "Content-Type": "application/json",
      "Content-Length": String(Buffer.byteLength(body)),
      "CF-Connecting-IP": "192.0.2.1",
    },
    body,
  }), env);
}

const allow = { limit: () => ({ success: true }) };

test("band enquiries go to the band with the visitor as reply-to", async () => {
  const messages = [];
  const env = { ENQUIRIES: allow, EMAIL: { send: message => messages.push(message) } };
  const response = await submit(env, { to: "other@example.org", Date: "2028-02-29", Details: "Two\nlines" });
  assert.equal(response.status, 204);
  assert.equal(messages.length, 1);
  const [message] = messages;
  assert.equal(message.to, "glostergladiatorsscoutband@gmail.com");
  assert.equal(message.replyTo, booking.Email);
  assert.match(message.text, /Summer fête/);
  assert.match(message.text, /2028-02-29/);
  assert.match(message.text, /Two\nlines/);
});

test("rejects cross-site, invalid and excessive enquiries before sending", async () => {
  const env = { ENQUIRIES: allow };
  assert.equal((await submit(env, {}, "https://other.example")).status, 403);
  for (const fields of [{ Name: " " }, { Email: "a@b.co\nBcc: x@example.org" }, { Date: "2027-02-29" }]) {
    assert.equal((await submit(env, fields)).status, 400);
  }
  assert.equal((await submit(env, { Details: "x".repeat(17000) })).status, 413);
  assert.equal((await submit({ ENQUIRIES: { limit: () => ({ success: false }) } })).status, 429);
});

test("reports a delivery failure when the email service rejects the enquiry", async () => {
  const env = { ENQUIRIES: allow, EMAIL: { send: async () => { throw new Error("Unavailable"); } } };
  assert.equal((await submit(env)).status, 503);
});
