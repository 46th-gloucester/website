# Website setup

## Run locally

Install Node.js 24. From the repository root, run the following commands.

```sh
npm ci
npx --no-install wrangler dev --local
```

Open [localhost:8787](http://localhost:8787). Wrangler serves the files in [public](public) without Cloudflare credentials.

## Tests

Install [actionlint](https://github.com/rhysd/actionlint/releases) and run the same checks as GitHub Actions.

```sh
actionlint
npx --no-install wrangler deploy --dry-run
```

GitHub also checks the pull request title when you open or edit a pull request.

## Production

Restrict the GitHub `production` environment to the `main` branch.

Set the `CLOUDFLARE_ACCOUNT_ID` environment variable and `CLOUDFLARE_API_TOKEN` environment secret.

Set the `DEPLOY_ENABLED` repository variable to `true` to enable automatic deployment.
