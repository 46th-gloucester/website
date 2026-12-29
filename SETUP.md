# Website setup

## Run locally

Install Node.js 24. From the repository root, run the following commands.

```sh
npm ci
npx --no-install wrangler dev --local
```

Open [localhost:8787](http://localhost:8787). Wrangler builds and serves the site locally without Cloudflare credentials.

Edit pages in [src](src) and the shared layout in [src/_includes](src/_includes). Eleventy copies [public](public) into the generated site unchanged. Run `npm run build` to generate `_site` without starting Wrangler.

## Tests

Check the Worker configuration with a dry run.

```sh
npx --no-install wrangler deploy --dry-run
```

GitHub also checks the pull request title when you open or edit a pull request.

## Production

Restrict the GitHub `production` environment to the `main` branch.

Set the `CLOUDFLARE_ACCOUNT_ID` environment variable and `CLOUDFLARE_API_TOKEN` environment secret.

Set the `DEPLOY_ENABLED` repository variable to `true` to enable automatic deployment.
