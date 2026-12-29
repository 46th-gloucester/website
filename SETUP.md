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

The `scout-website` Worker serves a public preview on `workers.dev`. Keep private content out of `public`. The `noindex` header discourages search indexing but does not restrict access.

Restrict the GitHub `production` environment to the `main` branch. Set its `CLOUDFLARE_ACCOUNT_ID` variable and `CLOUDFLARE_API_TOKEN` secret. Use a dedicated token with Editor access to the existing website Worker.

Set the repository variable `DEPLOY_ENABLED` to `true` to deploy after checks pass on pushes to `main`. Only the current head of `main` is published. Set it to `false` to pause future deployments.
