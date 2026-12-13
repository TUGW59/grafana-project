# BloomAtlas Seasonal Observation Atlas

This custom Superset chart groups observations by continent and calendar month. Superset queries a dedicated PostgreSQL dataset, with species and family filters applied before aggregation. Percentages use the filtered total within each continent. Unknown geography and month have their own categories, while a count of zero describes the current snapshot. The chart names the snapshot version and student developer.

## Final delivery setup (bundled release)

From the repository or extracted ZIP root on Ubuntu/WSL2, with Docker Compose, Python 3 and internet access:

```bash
bash start-superset.sh
```

The separate final Compose stack builds the pinned frontend in Docker, imports the bundled manifest-validated data, generates persistent private credentials, and creates the saved custom chart. No external Superset checkout or host Node/npm is needed. The script checks HTTP health, SQL observation count, source hash and the saved chart ID, then prints the chart URL and password-file command. The first frontend build is resource-intensive (Node heap 4500 MB); allocate adequate Docker RAM and disk. Use `BLOOMATLAS_SUPERSET_PORT=8089` if 8088 is occupied. Use `bash start-superset.sh status` or `bash start-superset.sh stop` with the same port setting. New manifest hashes use distinct Compose projects and private state directories; old staging volumes are not reused or removed.

**Final clean-install acceptance (13 December 2026):** [GitHub Actions job](https://github.com/TUGW59/grafana-project/actions/runs/49104869308/job/151051062348) passed on commit `af566d6`: Docker frontend build, 536 observations in 322 aggregate groups, SQL source SHA-256 match, automatic saved chart, Chromium rendering with student attribution, and a second successful start with the same chart ID. Interactive species/family filters, percentage display and tooltips were not separately exercised by this final browser smoke test. The historical checks below concern older private snapshots.

## Legacy local setup (historical staging)

1. Check out Apache Superset tag `4.1.2` in a dedicated directory. Use Node `18.19.1` and npm `10.2.4`. Run `bash superset/build-frontend.sh /absolute/path/to/superset-checkout` from the BloomAtlas repository.
2. Run `python3 superset/export_analytics.py --dataset /path/to/local/package --out /private/path/seasonal.csv`. The exporter checks the package hashes and writes grouped counts. Keep the CSV local while distribution is HOLD.
3. Run `python3 superset/prepare-local-env.py --csv /private/path/seasonal.csv --assets /absolute/path/to/superset-checkout/superset/static/assets --out /private/path/compose.env`. This creates a private mode-600 file with distinct random local credentials. Keep it outside the repository. To sign in, read `BLOOMATLAS_SUPERSET_PASSWORD` from this file locally; do not paste it into a URL or publish it.
4. Run `docker compose --project-name bloomatlas-superset -f superset/compose.yaml --env-file /private/path/compose.env up -d --build`. Open `http://127.0.0.1:8088` and sign in as `admin` with the local password. The SQL seed and a separate `superset_meta` database are created when a new analytics volume is initialized. Use a fresh project name to test a new snapshot. The backend image installs the official Superset 4.1.2 PyPI release with the pinned upstream dependencies in `constraints-4.1.2.txt`.

## Acceptance

In Charts, create a chart using the `seasonal_observations` dataset and select **BloomAtlas Seasonal Observation Atlas**. Run the query and compare the total to the exported CSV. Add species and family filters, then verify the resulting counts, percentage denominator, student attribution, and empty state. Save the chart and reopen it to verify query and filter persistence. Keep the database and Grafana stack in separate Compose projects.

Verified locally: the export contains 449 observations in 266 groups; PostgreSQL returns the same aggregate; the frontend compiled with the custom plugin registered; two model tests passed; the Superset 4.1.2 backend responds at `/login/` and its metadata has one analytics connection, one dataset and one admin. Chart picker, Explore query/render, save/reopen and interactive filtering still require signed-in browser acceptance.

**538 private staging acceptance (6 December 2026):** A separate `seasonal_observations_538_staging` table and Superset dataset ID 2 contain 322 grouped rows summing to 538; the original `seasonal_observations` remains 266/449. The signed-in chart picker exposed the BloomAtlas custom plugin. Explore rendered 538 recorded observations; a `Vitex agnus-castus` filter rendered 4. Chart ID 2 reopened with that filter, and private draft dashboard ID 2 rendered the custom chart. The filter was removed, chart ID 2 overwritten, and its canonical `slice_id=2` reopened with empty filters and 538 recorded observations. The dataset is private and not publication approved.
