# Maintaining Weekly Frontier

Run commands from the repository root.

## Setup

Use Python 3.12 or newer. Create a virtual environment with `python3 -m venv .venv`, activate it with `source .venv/bin/activate`, then install `pip install -r requirements.txt`. Copy `.env.example` for reference; variables must be exported (dotenv files are not loaded). Set `LLM_API_KEY`, `LLM_MODEL`, and `LLM_BASE_URL`. Never commit credentials.

In GitHub, configure secrets `LLM_API_KEY` and `LLM_BASE_URL`, and repository variable `LLM_MODEL`. The workflow also accepts the base URL as a variable and the model as a secret. Enable Actions permissions to write repository content, create pull requests, and trigger workflows. Daily archives and briefing changes go through review PRs that the news workflow merges automatically.

## Commands

```sh
python scripts/frontier.py collect --dry-run
python scripts/frontier.py daily --dry-run
python scripts/frontier.py daily --date 2026-11-18
python scripts/frontier.py generate --week-of 2026-11-16 --date 2026-11-18 --dry-run
python -m unittest discover -s tests
```

`collect` archives feed records only. `daily` collects new records and updates the current week's topic briefings. `generate` curates eligible archived records for the current reporting week (or `--week-of` when set). `--date` is the collection/coverage day shown as **Coverage through** (defaults to the **UTC** run day). Leave it blank for today; do not put the week Monday there—use `--week-of` / `week_of` for that. Polling always reads current feeds and cannot reconstruct expired history. Future publication timestamps are excluded.

Each topic briefing appends at most **5 new stories per day** (`daily_story_limit`). Published stories are never replaced or removed; the week stacks across days. The model ranks only newly seen candidates for relevance, impact, and strength of evidence, and is instructed to choose one source per event. Retained stories keep their summaries, citations, and reviewer edits. The model summarizes new selections from their archived excerpts. AI rankings give extra weight to substantive releases, research, and developer tooling from major AI labs while retaining independent research and reporting.

A `data/editions/week-of-YYYY-MM-DD.json` checkpoint tracks the candidate URLs per topic, the coverage date, and whether the reporting period has ended. Reruns with the same candidate URLs reuse the published selection. Once `finalized` is true, further generate runs no-op unless `--regenerate` is set. `--regenerate` may reconsider previously unselected URLs but still does not delete published stories.

Generation validates every topic before writing reader-facing pages and checkpoints. Raw archives may remain after generation failure, allowing a local retry without losing collected records. Dry runs write nothing, but fetch feeds and may call the model. Local commands operate on the current checkout; they do not query GitHub review state or publish PRs.

## Schedule and review lifecycle

The News archive workflow runs at **06:00 UTC daily** to collect feeds and update the current Monday–Sunday briefing. A second cron at **07:00 UTC** finalizes the previous reporting week. Mode maps each cron to a job using its intended UTC fire date, so late GitHub starts still run instead of becoming successful no-ops. These are target times, not real-time guarantees.

There is one review PR per update for a reporting week. Its branch begins `news/week-of-YYYY-MM-DD-update-<first-update-date>`. After tests and feed validation, the news workflow merges that PR into the default branch and dispatches Publish site (token merges do not trigger other workflows on their own). The next daily run starts from the merged pages and opens a fresh update PR for the same reporting week. A same-day rerun after merging does not recreate that update. A rejected PR is not silently resurrected; reopen the latest rejected weekly review to resume updates. If a PR is left open manually, the next run resumes it from its latest head, preserves reviewer commits, and never force-pushes; merge conflicts fail safely.

Weekly Markdown stays at `weekly/<year>/week-of-YYYY-MM-DD.md` and `topics/<topic>/<year>/week-of-YYYY-MM-DD.md`. Current-week pages show a coverage date and an in-progress notice. Navigation points to the latest available reporting week.

At **07:00 UTC daily**, the workflow refreshes the **current** reporting week from archives (no new feed poll). If the prior week is still open, the same run appends late Sunday stories (≤5 new) and marks that prior edition finalized. After finalization, later runs leave that prior week alone. Pending archive records on the open review PR are included, so Monday's current-week PR does not need to merge before Sunday stories can be summarized. Each source URL appears at most once per topic briefing.

Manual dispatch supports `daily` or `generate`, an optional collection/coverage day (`date`, default today), and an optional reporting-week Monday (`week_of`). It runs the selected branch and targets content PRs to that branch, allowing feature-branch testing before merging. Scheduled runs use the default branch and today’s coverage date. Local `daily` always targets its date's current week; workflow dispatch also accepts an explicit week override.

Orchestration lives in `scripts/news_workflow.py` and uses the runner's Git and GitHub CLI. It reads pending archives for deduplication, collects, then checks out the open review head before modifying content. A pushed branch without a PR, for example after an API failure, can be recovered by opening its PR manually. Do not run orchestration from an untrusted checkout with publishing credentials.

GitHub's workflow token does not trigger additional workflows when it opens, updates, or merges a PR. The news job therefore runs tests and builds publication feeds before pushing, then merges and dispatches Publish site so the magazine deploys. Human-created content PRs still need a manual merge; Publish site runs on push to main after that merge.

## Sources and editorial policy

Edit `config/sources.yaml` to add feeds. The current **42 sources** cover AI research and tooling alongside technology, world affairs, economics, science, and business. AI draws on official updates, research papers, tooling, and the Last Week in AI roundup. Only active sources are eligible for new selections. World-affairs sources include BBC World, Deutsche Welle, Al Jazeera, Bloomberg, and WSJ. Finance combines central-bank publications with economic and market reporting. Business includes BBC, Financial Times Companies, Fortune, Business Insider, and WSJ; business entries also supply finance candidates. See the [source curation notes](sources.md) for selection rationale and feed checks, including blocked, stale, and title-only feeds.

Newly seen eligible articles enter the ranking pool. The model reviews a local shortlist (up to 30 candidates), with a title and excerpt for each, and selects at most 5 new picks for that day. Eligibility still requires an in-week publication date and enough source text to support a source-linked summary.

Feed text is capped at 12,000 characters per record. When a summary has 80 characters or fewer, the collector tries embedded RSS/Atom content. Only sources with `fetch_article: true` can then fall back to a public article. The `format` setting selects a dated HTML index reader in `scripts/public_articles.py`. Date-only entries use midnight in Los Angeles. The collector checks the reporting week and preceding Sunday for page-based collection, so the Monday run can capture late Sunday publications before finalization.

Page requests use HTTPS on the configured host, reject redirects, check robots.txt, and wait at least one second between requests to each host. Per source, at most 12 article attempts run per batch. Page excerpts are capped at 600 characters. Check `attempted`, `extracted`, `deferred`, and any `first_error` in `data/collections/YYYY-MM-DD.json`. Failed or deferred articles stay eligible on subsequent polls while still in range. Existing archives are not backfilled.

New AI summaries include a section and source type. The site groups stories by section in editorial order. Date sorting interleaves sections. Archived Markdown keeps its append order and records whether each summary used a feed, publisher index, or article excerpt.

Daily polling cannot guarantee completeness. Attribute disputed claims and lab claims, identify preprints as unreviewed, and treat significance as analysis. The news workflow merges without a human gate; model generation does not independently fact-check stories, and invalid responses fail the run instead of being silently repaired.

Feed requests use a 60-second timeout. Model calls use a 10-second connection timeout and configurable `llm_timeout_seconds` read timeout (300 seconds by default). Transient request failures are retried up to three attempts. Collection and topic-generation progress appear in workflow logs. The successful incremental-workflow test collected all 17 sources configured at that time and generated the weekly briefings; subsequent source changes need their own feed checks.

## Magazine site and publication feeds

The public magazine UI is a Next.js static site in `site/`. It reads committed Markdown under `weekly/` and `topics/` at build time. The homepage and archived overviews lead with the first AI story when available and otherwise use the weekly highlight. This ordering only affects the website.

Use Node.js 26 and the pnpm version pinned in `site/package.json`. Run `pnpm dev` from `site/` for local development. Commit dependency changes with `site/pnpm-lock.yaml`.

```sh
cd site
pnpm install --frozen-lockfile
pnpm build
cd ..
python scripts/publish_feeds.py --output site/out
```

`pnpm build` writes `site/out`. `publish_feeds.py` merges the original 14 Atom/RSS files into that folder and does not overwrite an existing `index.html` (the Next homepage owns it). Use `--base-url` to override the public URL. Full Git history preserves the first publication timestamp and latest update timestamp. Stable entry IDs survive daily changes and corrections. Topic feed entries link to the website briefings. All-topics feed entries link to the corresponding weekly archive in the repository.

Feeds retain the latest 52 editions per stream: `feed.xml`, `feed.rss.xml`, `feeds/<topic>.xml`, and `feeds/<topic>.rss.xml`. Topic briefings are embedded in the main edition feed. Only generated public content is uploaded to Cloudflare Pages; raw archives, credentials, configuration, and logs are excluded. Feed entry IDs stay stable across hosting changes; update subscription links if the public base URL changes.

The Publish site workflow (`.github/workflows/publish-site.yaml`) builds the Next app, merges feeds into `site/out`, and deploys that folder to the Cloudflare Pages project `weekly-frontier` via Wrangler. Configure repository secrets `CLOUDFLARE_API_TOKEN` (Pages Edit) and `CLOUDFLARE_ACCOUNT_ID`. The public base URL is `https://weekly-frontier.cyborgoat.com/`. Update subscription links, `site/lib/site.ts`, and the builder base URL together if hosting changes. Optionally redirect `www.cyborgoat.com/weekly-frontier/*` from the portfolio site to the new host.
