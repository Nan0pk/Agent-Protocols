# model-hierarchy (Model Atlas)

AI model rankings with evidence attached, refreshed daily by a workflow, published as a
static dashboard (Python 3.12 package `hierarchy`, Node for dashboard tests). MIT.
Observed at `96b8ff4` on 2026-12-05: `tests` and `daily` workflows green.

## Set up and check (the CI steps)

```bash
cd model-hierarchy && python3 -m pip install -e '.[dev]' && npm ci
```

```bash
python -m hierarchy validate && pytest -q && ruff check hierarchy tests && npm test && python -m hierarchy boards && python -m hierarchy subscriptions && python -m hierarchy demo --reps 200
```

`pip-audit` on the requirements: no known vulnerabilities.

## F6 — the Arena source is failing (issue #23)

`data/leaderboards/fetch_status.json`: `arena_text` failed on 2026-12-04 with
`https://datasets-server.huggingface.co/filter -> HTTP 500`. The pipeline did the right thing:
it kept the last good snapshot and opened issue #23, which closes itself when every source
succeeds.

Re-tested 2026-12-05: `/filter` (dataset `lmarena-ai/leaderboard-dataset`, config
`text_style_control`, split `latest`, `where="category"='overall'`) **timed out after 60 s,
twice**. `/rows` and `/splits` answer at once; `/rows` reports `num_rows_total` 11,320 for
that split, with `category` on every row. The code is `_hf_rows` in
`hierarchy/fetch/base.py`; `_arena_values_from_rows` already filters `category == "overall"`
on the client.

**Fix options** (pick one, say why in the PR):

1. Fall back from `/filter` to `/rows` when `/filter` errors or times out, paging the whole
   split (about 114 requests of 100 rows) and filtering on the client. Simple; slower.
2. Read the split's Parquet export (the datasets-server `/parquet` endpoint lists the files)
   and filter locally. One download; adds a Parquet reader dependency.

Either way, keep the existing guards: reject a truncated roster
(`Arena pagination ended before the complete roster was received`), keep the last good
snapshot on failure, and never refresh dates on data that was not re-fetched. Add a test that
fakes a `/filter` failure and checks the fallback returns the same overall roster. Set a
request timeout so a hang fails fast. Done when a real daily run records `arena_text` as `ok`
and issue #23 closes.

## C3 — CI trust boundary

6 unpinned actions, 2 checkouts keep credentials, no PR cancellation. Pin to full SHAs
(comment the version), `persist-credentials: false`, a concurrency group for PRs, and add
`.github/dependabot.yml` (`github-actions`, `pip`, `npm`). **Careful with `daily.yml`:** it
commits refreshed data back to `main`, so it needs `contents: write` and credentials for that
push. Scope `contents: write` to that one job, keep its trigger `schedule` /
`workflow_dispatch` (never `pull_request`), and document why its checkout keeps credentials,
or push with an explicit token step. If the audit tool cannot express that exception, say so
in the PR rather than weakening the workflow.

## Housekeeping

15 merged `arena/*` branches to delete (HOUSEKEEPING.md A). `LICENSE`: move the appended
data-attribution note to `NOTICE` so GitHub detects MIT (H5).
