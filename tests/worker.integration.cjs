const assert = require("node:assert/strict");
const { test } = require("node:test");
const { unstable_startWorker } = require("wrangler");

test("the website serves static pages and returns 404 for missing pages", async t => {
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

  for (const path of ["/", "/sections/beavers/"]) {
    const page = await fetch(origin + path);
    assert.equal(page.status, 200, path);
    assert.match(page.headers.get("content-type"), /^text\/html/);
  }

  const missing = await fetch(origin + "/missing-page");
  assert.equal(missing.status, 404);
  assert.equal(missing.headers.get("x-robots-tag"), "noindex");
});
