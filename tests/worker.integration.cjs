const assert = require("node:assert/strict");
const { test } = require("node:test");
const { unstable_startWorker } = require("wrangler");

test("the Worker validates enquiries and fails closed without credentials", async t => {
  const worker = await unstable_startWorker({
    config: "wrangler.jsonc",
    envFiles: [],
    dev: {
      server: { hostname: "127.0.0.1", port: 0 },
      inspector: false,
      watch: false,
      persist: false,
      logLevel: "error",
    },
  });
  t.after(() => worker.dispose());
  await worker.ready;
  const origin = (await worker.url).origin;
  const booking = { Name: "Sam", Email: "sam@example.org", Event: "Fair", Venue: "Park", Date: "" };
  const submit = body => fetch(origin + "/api/band", {
    method: "POST",
    headers: { Origin: origin, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  assert.equal((await fetch(origin + "/")).status, 200);
  assert.equal((await submit({})).status, 400);
  assert.equal((await submit(booking)).status, 400);
  assert.equal((await submit({ ...booking, "cf-turnstile-response": "token" })).status, 503);
});
