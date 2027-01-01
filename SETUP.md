# Website setup

## Run locally

Install Node.js 24. From the repository root, run the following commands.

```sh
npm ci
npm run dev
```

Open [localhost:8787](http://localhost:8787). Wrangler builds and serves the site locally without Cloudflare credentials.

Edit pages in [src](src), shared layouts in [src/_includes](src/_includes) and styles, scripts and static assets in [public](public). Local development keeps assets readable. Run `npm run build` to regenerate `_site` with minified HTML, CSS and JavaScript.

## Tests

Run the Worker tests and check the configuration with a dry run.

```sh
npm run build
node --test
npx --no-install wrangler deploy --dry-run --env=""
```

GitHub also checks the pull request title when you open or edit a pull request.

## Enquiries

Wrangler simulates email locally. Use sample details only. Inspect captured messages in the local dashboard.

Before enabling live enquiries, onboard `mail.46thgloucester.org.uk` for [Cloudflare Email Sending](https://developers.cloudflare.com/email-service/get-started/send-emails/) and verify the band inbox as a destination. Keep the delivery restriction in `wrangler.jsonc` in sync with `bandEmail` in `src/_data/links.json`.

## Production

Restrict the GitHub `production` environment to the `main` branch.

Set the `CLOUDFLARE_ACCOUNT_ID` environment variable and `CLOUDFLARE_API_TOKEN` environment secret.

Set the `DEPLOY_ENABLED` repository variable to `true` to enable automatic deployment.
