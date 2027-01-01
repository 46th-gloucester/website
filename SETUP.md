# Website setup

## Run locally

Install Python 3.13, uv and Node.js 24. From the repository root, run the following commands.

```sh
uv sync --locked
npm ci
npm run dev
```

Open [localhost:8787](http://localhost:8787). Wrangler builds and serves the site locally without Cloudflare credentials.

Edit pages in [src](src), shared layouts in [src/_includes](src/_includes) and styles, scripts and static assets in [public](public). Local development keeps assets readable. Run `npm run build` to regenerate `_site` with minified HTML, CSS and JavaScript.

## Tests

Run the Worker tests and check the configuration with a dry run.

```sh
npm run build
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked ty check
uv run --locked playwright install --only-shell chromium
uv run --locked python -m unittest discover -b -s tests
uv run --locked pywrangler sync
npx --no-install wrangler deploy --dry-run --env=""
node --test tests/*.integration.cjs
```

GitHub also checks the pull request title when you open or edit a pull request.

## Production

Restrict the GitHub `production` environment to the `main` branch.

Set the `CLOUDFLARE_ACCOUNT_ID` environment variable and `CLOUDFLARE_API_TOKEN` environment secret.

Set the `DEPLOY_ENABLED` repository variable to `true` to enable automatic deployment.
