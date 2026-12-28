# Weekly Frontier

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/weekly-frontier-logo-dark.png">
  <img src="assets/brand/weekly-frontier-logo.png" alt="Weekly Frontier — folded-page W and rising horizon" width="640">
</picture>

A weekly reading companion for people following developments in AI, technology, politics, finance, science, and business. Browse concise briefings, explore a topic, and follow the source links for the original reporting.

**Read online:** [weekly-frontier.cyborgoat.com](https://weekly-frontier.cyborgoat.com/)

## Read the latest edition

<!-- navigation:start -->
Latest available: [December 28, 2026–January 3, 2027](weekly/2026/week-of-2026-12-28.md)
Current reporting week — coverage is incomplete.

### 2026

- [December 28, 2026–January 3, 2027](weekly/2026/week-of-2026-12-28.md)
- [December 21–27, 2026](weekly/2026/week-of-2026-12-21.md)
- [December 14–20, 2026](weekly/2026/week-of-2026-12-14.md)
- [December 7–13, 2026](weekly/2026/week-of-2026-12-07.md)
- [November 30–December 6, 2026](weekly/2026/week-of-2026-11-30.md)
- [November 23–29, 2026](weekly/2026/week-of-2026-11-23.md)
- [November 16–22, 2026](weekly/2026/week-of-2026-11-16.md)
- [November 9–15, 2026](weekly/2026/week-of-2026-11-09.md)
<!-- navigation:end -->

## Explore by topic

| Topic | What you’ll find |
| --- | --- |
| [AI](topics/ai/README.md) | Research papers, model releases, evaluations, datasets, and research tools. |
| [Technology](topics/technology/README.md) | Computing, digital infrastructure, platforms, and emerging technologies. |
| [Politics](topics/politics/README.md) | International developments, public policy, and political reporting. |
| [Finance](topics/finance/README.md) | Monetary policy, economic developments, and financial news. |
| [Science](topics/science/README.md) | Research discoveries, space, and developments across science. |
| [Business](topics/business/README.md) | Companies, industries, markets, and changes in how business operates. |

## How the briefings work

Feeds are gathered daily at **06:00 UTC**. Each run considers the articles collected for the current Monday–Sunday briefing and labels pages with **Coverage through** that run’s UTC day (today unless a backfill date is set). A local filter shortlists candidates per topic; the model appends up to **5 new stories per topic per day**. Earlier picks stay on the page. Retained stories keep their summaries and reviewer edits.

Daily runs open a review PR for the week's coverage, merge it automatically after validation, and publish the site. The next daily run opens a fresh update PR for the same weekly pages. Existing subscriptions keep the same edition identity as its content is updated.

From **07:00 UTC**, generate refreshes the current week from archives and finalizes the prior week if it is still open (late Sunday catch-up, then lock). Reporting periods use source publication dates in Los Angeles time. Current-week coverage is labeled as in progress.

## Sources and reading notes

The collection draws on publisher feeds, research labs, and paper announcements. Summaries use feed text and, for selected AI sources, short excerpts from public publisher pages. Follow the source links for context and detail.

Selection is limited and coverage may be incomplete, especially when collection begins partway through a week. Briefings are not exhaustive surveys or independently fact-checked reporting. “Why it matters” adds interpretation to the reported information.

AI coverage includes unreviewed preprints, lab claims, and technical commentary. World-affairs coverage draws on BBC World, Deutsche Welle, Al Jazeera, Bloomberg, and the Wall Street Journal; publisher and geographic coverage remains selective. Read across sources when assessing a claim. See the [source curation notes](docs/sources.md) for how feeds are selected.

## Behind the collection

For source configuration, automation, and local commands, see the [maintainer guide](docs/maintenance.md).

## License

Repository materials are provided under the [MIT license](LICENSE). Linked articles and other source materials remain subject to their publishers’ terms.

## Subscribe

[![Subscribe via Atom](assets/badges/atom.svg)](https://weekly-frontier.cyborgoat.com/feed.xml) [![Subscribe via RSS](assets/badges/rss.svg)](https://weekly-frontier.cyborgoat.com/feed.rss.xml)

Add either feed to your reader. Each week keeps a stable feed entry; its content and update timestamp change as daily updates are reviewed and merged. Feed readers may handle updates differently.
