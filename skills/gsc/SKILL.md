---
name: gsc
description: "Multi-agent toolkit for Google Search Console. Read side: search analytics (queries / pages / devices / countries / time-series), CTR-vs-position curve checks, sitemap inventory and error counts, URL inspection (indexing state, last crawl, rich results), origin-level Core Web Vitals via CrUX, per-URL PageSpeed Insights / Lighthouse. Write side: submit and delete sitemaps. Triggers on: gsc, search console, organic search, ctr, indexing, sitemap, core web vitals, lcp, inp, cls, lighthouse, pagespeed, seo audit, backlinks, domain authority, security headers, structured data, json-ld, organic traffic or clicks dropping, top queries, top pages, title tags, meta descriptions."
user-invokable: true
argument-hint: "[command] [site-or-url] [options]"
license: MIT
metadata:
  author: arcbaslow
  version: "0.1.0"
  category: gsc
---

# GSC: Multi-Agent Toolkit

**Invocation:** `/gsc $1 $2` where `$1` is the command and `$2` is the
Search Console property (a domain like `example.com`, a domain
property like `sc-domain:example.com`, or a URL prefix like
`https://example.com/`).

**Scripts:** Located at the plugin root `scripts/` directory.

A toolkit for everything you would normally pull from Search Console
plus the two adjacent APIs (PageSpeed Insights and Chrome UX Report).
All data flows through Google's own ADC auth - no user-registered
OAuth client and no service account required.

## Commands

`commands/…` means: read that file in this skill's directory and follow it. Load only the one you need.

| Command | What it does | How |
|---------|--------------|-----|
| `audit <site>` | Deterministic parallel audit, markdown by default | `commands/audit.md` |
| `queries` / `pages` / `devices` / `countries` / `trends` / `appearance <site>` | Search analytics by that dimension; trends cover 90 days | `commands/search-analytics.md` |
| `ctr <site>` | CTR against the position curve for top queries | `commands/ctr-curve.md` |
| `inspect <site> <url>` | Indexing state, last crawl, rich results | `commands/url-inspect.md` |
| `cwv <site>` | Origin-level Core Web Vitals (CrUX) | `commands/core-web-vitals.md` |
| `pagespeed <url>` | Per-URL Lighthouse | `commands/pagespeed.md` |
| `sitemaps <site>` | Sitemaps with error and warning counts | `commands/sitemaps.md` |
| `backlinks <domain>` | Domain authority: Tranco and Open PageRank | `commands/backlinks.md` |
| `page-experience <host>` | Observatory, SSL Labs, header probe | `commands/page-experience.md` |
| `structured-data <site>` / `<url>` | JSON-LD checks | `commands/structured-data.md` |
| `benchmarks` | CWV thresholds and the CTR curve | `python scripts/gsc_benchmarks.py` |
| `auth` / `sites` | Print the gcloud command / list properties | `python scripts/gsc_auth.py --adc` / `--sites` |

Writes, which need the `webmasters` scope and a `y/N`: `submit-sitemap <site> <feedpath>`,
`delete-sitemap <site> <feedpath>`, `add-site <site>`, `delete-site <site>`. All four follow
`commands/sitemaps.md`.

For a question without a command, pick the row that answers it: "why am I losing traffic" is
`trends` plus `queries` and `pages`, "which titles should we improve" is `ctr`, "is this URL
indexed" is `inspect`, "full health check" is `audit`.

## Authentication

Before any analysis command, verify auth:

```
python scripts/gsc_auth.py --check
```

If auth fails, prefer Google's own ADC path - install gcloud and run:

```
python scripts/gsc_auth.py --adc          # prints the gcloud command
python scripts/gsc_auth.py --adc --write  # same, but include webmasters write
```

Run the printed command, then `--check` again. For sitemap CRUD and
site CRUD the scope must include `webmasters` (without the .readonly
suffix).

Fallback (no gcloud available, e.g. CI):

```
python scripts/gsc_auth.py --oauth --client-secret-file <path>
```

Credentials sources, tried in order:
1. `GOOGLE_APPLICATION_CREDENTIALS` env var (service account / external account)
2. gcloud user ADC at `~/.config/gcloud/application_default_credentials.json`
3. Legacy OAuth at `~/.claude/gsc-credentials.json`

## Property formats

GSC accepts both domain properties and URL-prefix properties. The
scripts accept either form, plus a bare domain:

- `example.com`           → normalised to `sc-domain:example.com`
- `sc-domain:example.com` → used as-is (domain property)
- `https://example.com/`  → used as-is (URL-prefix property)

## Date ranges

GSC search analytics has a roughly 2-day reporting lag, so the helper
defaults to a window that ends three days back to ensure all dates in
the window are complete.

- Search analytics (queries, pages, devices, countries): 28 days default
- Time-series: 90 days default
- CrUX: aggregates the last 28 days (or weekly history up to 40 periods, default 25)

Override the window via `--days N` on any command.

## Benchmarks

`scripts/gsc_benchmarks.py` exposes:

- Google's official Core Web Vitals thresholds (LCP, INP, CLS, FCP, TTFB)
- Average organic CTR by SERP position (positions 1-20)

Findings that include a `metric` / `metric_value` pair are auto-enriched
with verdicts by the markdown reporter - `good`, `needs_improvement`,
or `poor` for CWV; `on_curve`, `above_curve`, `below_curve`, or
`below_curve_critical` for CTR.

## Markdown output

Audit runs default to plain markdown (no emoji). The report includes
the site context (permission level, sitemap count, homepage probe),
the data-confidence label, benchmark verdicts inline with findings,
and a collapsed raw-JSON appendix per agent. Pass `--format html` or
`--format pdf` for the other renderings.

## After Analysis

After any analysis command, offer:

- "Want the full audit? Use `/gsc audit <site>`"
- "Want per-URL CWV instead of origin-level? Use `/gsc pagespeed <url>`"

## Before interpreting results

Read the matching section of [docs/BEHAVIOR.md](../../docs/BEHAVIOR.md). Missing data is not zero, top
rows are not a full export, and JSON-LD verdicts are not rich-result eligibility.
