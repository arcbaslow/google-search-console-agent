# Command reference

Every feature is a Python CLI. Same flags across runtimes.

## Site / overview

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_auth.py --sites` | List accessible Search Console properties |
| `python scripts/gsc_admin.py --site X --get-site --json` | Get one site |
| `python scripts/gsc_admin.py --site X --list-sitemaps --json` | List sitemaps + error/warning counts |

## Search analytics

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_data.py --site X --queries --days 28 --rows 100 --json` | Top queries |
| `python scripts/gsc_data.py --site X --pages --days 28 --rows 100 --json` | Top pages |
| `python scripts/gsc_data.py --site X --devices --days 28 --json` | Device split |
| `python scripts/gsc_data.py --site X --countries --days 28 --rows 25 --json` | Country split |
| `python scripts/gsc_data.py --site X --timeseries --days 90 --json` | Daily time-series |
| `python scripts/gsc_data.py --site X --appearance --days 28 --json` | Search-appearance breakdown |
| `python scripts/gsc_data.py --site X --report --dimensions query,page --days 28 --rows 500 --json` | Custom multi-dim report |
| `python scripts/gsc_data.py --site X --queries --filter "query CONTAINS 'pricing'" --json` | Filtered query |

## URL inspection

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_admin.py --site X --url https://X/foo --inspect --json` | One URL: indexing state, last crawl, rich results, canonical |

URL inspection is quota-heavy (2,000/day, 600/min per property). Use
sparingly; do not bulk-iterate.

## Core Web Vitals

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_crux.py --origin https://X --json` | Origin-level CrUX snapshot |
| `python scripts/gsc_crux.py --origin https://X --form-factor PHONE --json` | Phone-only |
| `python scripts/gsc_crux.py --origin https://X --history --json` | 25 weekly overlapping 28-day periods by default |
| `python scripts/gsc_crux.py --url https://X/foo --json` | Single-URL field data |
| `python scripts/gsc_psi.py --url https://X/foo --strategy mobile --json` | Per-URL Lighthouse (lab + field + scores) |

## Sitemaps (writes need `--write` ADC scope)

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_admin.py --site X --list-sitemaps --json` | List |
| `python scripts/gsc_admin.py --site X --feedpath URL --get-sitemap --json` | Get one |
| `python scripts/gsc_admin.py --site X --feedpath URL --submit-sitemap --json` | Submit |
| `python scripts/gsc_admin.py --site X --feedpath URL --delete-sitemap --json` | Delete |

## Backlinks / domain authority

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_backlinks.py --domain example.com --json` | Single domain - Tranco rank + Open PageRank (needs `OPENPAGERANK_V1_API_KEY`) |
| `python scripts/gsc_backlinks.py --compare site.com,comp1.com,comp2.com --json` | Competitor comparison |
| `python scripts/gsc_backlinks.py --tranco example.com --json` | Tranco-only lookup (no key) |

Open PageRank requires a newly issued key in `OPENPAGERANK_V1_API_KEY`; legacy keys are no longer supported by upstream. See [the key migration](BEHAVIOR.md#open-pagerank-key-migration).

## Page experience / security

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_page_experience.py --host example.com --json` | Everything - Observatory + SSL Labs + local headers |
| `python scripts/gsc_page_experience.py --host example.com --headers --json` | Local-only fast probe |
| `python scripts/gsc_page_experience.py --host example.com --observatory --json` | Mozilla Observatory only |
| `python scripts/gsc_page_experience.py --host example.com --ssl --json` | SSL Labs only |

No API keys are used for these probes. SSL Labs polls within a 120-second scheduling budget; upstream latency and overload can prevent a completed result.

## Structured data (JSON-LD)

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_structured_data.py --url https://X/foo --json` | Single-URL check |
| `python scripts/gsc_structured_data.py --site example.com --sample 25 --json` | Sitemap-wide audit (25 URLs sampled) |

Fetches remote HTML and parses JSON-LD locally. Returns `pass`, `partial`, `fail`, `untyped`, `invalid`, `unchecked` or `unsupported`, plus missing-field and fetch-coverage rollups. These are limited field checks, not rich-result eligibility decisions.

## Benchmarks

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_benchmarks.py --list` | Available metrics |
| `python scripts/gsc_benchmarks.py --compare lcp_p75_ms 3200` | CWV verdict |
| `python scripts/gsc_benchmarks.py --ctr-curve` | Position-CTR curve |
| `python scripts/gsc_benchmarks.py --compare ctr_position 3.1 --observed 0.048 --impressions 8200` | CTR vs curve |

## Reports

| Command | Purpose |
|---------|---------|
| `python scripts/gsc_audit.py --site X --output audit.md` | One-command full audit, markdown |
| `python scripts/gsc_audit.py --site X --with-backlinks --competitors a.com,b.com --output audit.md` | Same plus competitor comparison |
| `python scripts/gsc_audit.py --site X --with-page-experience --output audit.md` | Same plus Observatory + SSL Labs (slow; SSL Labs polls) |
| `python scripts/gsc_audit.py --site X --format html --output audit.html` | HTML version |
| `python scripts/gsc_audit.py --site X --format pdf --output audit.pdf` | PDF via WeasyPrint |
| `python scripts/gsc_report.py --site X --inputs a.json,b.json --format md --output audit.md` | Render from pre-collected agent outputs |
