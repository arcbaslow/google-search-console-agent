<p align="center">
  <img src="assets/hero.jpg" alt="Search Console Agent: a lighthouse sweeps its beam over hills made of web pages while a robot surveys with a theodolite, another times with a stopwatch and a crawler spider walks a thread." width="100%">
</p>

# Search Console Agent

Search performance, indexing and page experience.

[![Tests](https://github.com/arcbaslow/google-search-console-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/arcbaslow/google-search-console-agent/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/arcbaslow/google-search-console-agent?color=059669&label=release)](https://github.com/arcbaslow/google-search-console-agent/releases)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-059669?logo=python&logoColor=white)](#installation)
[![MIT license](https://img.shields.io/badge/license-MIT-475569)](LICENSE)

[Quick start](#quick-start) | [How an audit runs](#how-an-audit-runs) | [Example output](#example-output) | [Tests](#tests) | [Releases](#releases) | [Contributing](CONTRIBUTING.md)

A Python toolkit for Search Console analysis, with adapters for Search Analytics, URL Inspection, sitemaps, Chrome UX Report and PageSpeed Insights. Run a complete audit or retrieve one specific report as JSON.

## What you can do

| Area | Included capabilities |
| --- | --- |
| Search performance | Queries, pages, countries, devices, search appearance and time series |
| CTR diagnosis | Compare observed CTR with the bundled position-based reference curve |
| Indexing | Inspect a URL's indexed state and canonical; review sitemap errors |
| Performance | CrUX field data and history; PageSpeed Insights lab diagnostics |
| Site checks | JSON-LD validation, optional HTTP-header, TLS and external page-experience checks |
| Domain context | Optional Tranco and Open PageRank lookups; these are domain proxies, not a backlink index |
| Reporting | Prioritized Markdown audits, HTML and optional PDF |

## How an audit runs

```mermaid
flowchart LR
  A["Overview<br/>permission, sitemaps, homepage probe"] --> B["Search Analytics"]
  A --> C["CTR curve"]
  A --> D["CrUX field data"]
  A --> E["Structured data sample"]
  A -. "--with-backlinks" .-> F["Tranco and Open PageRank"]
  A -. "--with-page-experience" .-> G["Headers, Observatory, SSL Labs"]
  B & C & D & E & F & G --> H["Report with<br/>confidence label"]
  classDef step fill:#e8f6f1,stroke:#059669,color:#17202a
  class A,B,C,D,E,F,G,H step
```

`gsc_audit.py` runs the overview first, then the remaining checks in parallel. A worker that fails becomes a finding instead of stopping the audit. Confidence starts at `medium` and drops to `low` when search data fails or trend coverage is incomplete. URL Inspection is left out of the audit; run it per URL.

## Installation

Requires **Python 3.10+**. Live Google API calls require access to the relevant Search Console property and Google Cloud SDK for the default sign-in path.

```bash
git clone https://github.com/arcbaslow/google-search-console-agent.git
cd google-search-console-agent
python -m venv .venv
```

Activate with `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in Windows PowerShell, then:

```bash
python -m pip install -e ".[dev]"
```

PDF export is optional: install `.[pdf]` and the WeasyPrint runtime libraries described in [setup](docs/SETUP.md). Markdown and HTML work without that extra.

## Quick start

```bash
python scripts/gsc_auth.py --adc
# Run the printed gcloud command, then:
python scripts/gsc_auth.py --check
python scripts/gsc_auth.py --sites
python scripts/gsc_auth.py --quota-project YOUR_CLOUD_PROJECT_ID
```

Enable the APIs you intend to use in the quota project. Replace `example.com` with an accessible property:

```bash
python scripts/gsc_audit.py --site example.com --days 28 --output audit.md
python scripts/gsc_data.py --site example.com --queries --days 28 --rows 100 --json
```

| Input | Interpreted as |
| --- | --- |
| `example.com` | `sc-domain:example.com` |
| `sc-domain:example.com` | Domain property, unchanged |
| `https://example.com/` | URL-prefix property, unchanged |

The OAuth desktop-client fallback is `gsc_auth.py --oauth --client-secret-file client.json`.

### Generative AI Search Analytics

Run `python scripts/gsc_data.py --site example.com --report --scope generativeAi --json`
or call the MCP `search_analytics` tool with `scope="generativeAi"` for aggregate
clicks, impressions and CTR. AI rows omit average position. Data starts May 18, 2026.

| Search type | Group by | Filter by |
| --- | --- | --- |
| `web`, `webMultimodal` | page, country, date, device | page, country, device |
| `discover` | page, country, date | page, country |

Use the date range parameters for date filtering. Explicit scopes appear in the
result's `scope` field and use separate cache entries. Overall already includes AI:
if AI has 4 clicks and 140 impressions and overall has 22 and 860 with the same
filters, the total is 22 clicks and 860 impressions. Previous-period comparisons
and audits use overall performance. Explicit overall reports include position only
when the API returns it. Discover and Google News omit it. A previous-period
comparison includes position change only when both periods have a position.

See the [query reference](https://developers.google.com/webmaster-tools/v1/searchanalytics/query)
and Google's AI report guides for [Search](https://support.google.com/webmasters/answer/16984139)
and [Discover](https://support.google.com/webmasters/answer/16983858).

## Example output

![Search Console audit rendered from synthetic search and performance findings](assets/screenshot.png)

The screenshot is the actual Markdown report rendered for documentation, using **synthetic data**. Reproduce it without Google credentials or external requests:

```bash
python scripts/gsc_report.py --site sc-domain:example.com --inputs examples/demo/search.json,examples/demo/cwv.json --format md --output audit.md
```

Read the [generated report](examples/demo/report.md), [input fixtures](examples/demo/) or the longer, separately authored [sample audit](examples/sample-audit.md).

## Everyday commands

```bash
python scripts/gsc_data.py --site example.com --pages --days 28 --rows 100 --json
python scripts/gsc_data.py --site example.com --timeseries --days 90 --json
python scripts/gsc_admin.py --site example.com --list-sitemaps --json
python scripts/gsc_admin.py --site example.com --url https://example.com/pricing --inspect --json
python scripts/gsc_crux.py --origin https://example.com --form-factor PHONE --json
python scripts/gsc_psi.py --url https://example.com/pricing --strategy mobile --json
```

Use `gsc_data.py --start-row N` for one explicit Search Analytics page and
`gsc_psi.py --raw` to include complete Lighthouse diagnostics. Neither flag
adds automatic pagination.

Search Analytics also accepts inclusive PT `--start-date` / `--end-date`
windows, `--compare-previous` for aggregate comparisons, and hourly custom
reports with `--dimensions hour --data-state hourly_all`. CrUX `--diagnostics`
retains metric distributions and subparts. Audit/report `--redact` applies
best-effort display redaction; review the result before sharing.

For optional domain and page-experience checks:

```bash
python scripts/gsc_audit.py --site example.com --with-backlinks --output audit.md
python scripts/gsc_audit.py --site example.com --with-page-experience --output audit.md
```

Open PageRank requires a new OPR key in `OPENPAGERANK_V1_API_KEY`; Tranco can run without it. Page-experience checks contact third-party services and can take longer than the main audit. URL inspection is intended for targeted checks, not unrestricted bulk crawling.

### Agent workflow

The [router](skills/gsc/SKILL.md) exposes `/gsc audit`, `/gsc queries`, `/gsc cwv`, `/gsc pagespeed`, `/gsc inspect` and other commands. The [Python command reference](docs/COMMANDS.md) lets other runtimes run the same adapters.

### Sitemap and site management

Sitemap submission/deletion and site add/delete require the `webmasters` write scope and suitable property permissions. Print the write-scope sign-in command with `python scripts/gsc_auth.py --adc --write`.

Every write, including direct Python calls, prints the resolved property and sitemap URL to stderr and asks `Apply? [y/N]`. Only `y` executes it. Refusal or EOF returns a cancelled JSON result. There is no unattended-write bypass.

### Interpreting the results

The bundled CTR curve is a historical reference, not a prediction for every query or SERP. CrUX field data and Lighthouse lab results measure different conditions. Structured-data validation checks the implemented rules and cannot guarantee rich-result eligibility. Header and TLS diagnostics describe technical conditions; they do not prove a ranking effect.

The report defaults to `medium` confidence and drops to `low` when search-data retrieval fails or calendar-trend coverage is incomplete. That label is an audit convention, not an estimate of Search Console sampling.

## MCP

`scripts/gsc_mcp.py` exposes the adapters to MCP hosts: eight read tools and one write tool.

```bash
python -m pip install -e ".[mcp]"
gsc-mcp                      # stdio server with the read tools, server name google-search-console-agent
```

A host that already runs an MCP server (MCPServer on mcp 2.x, FastMCP on 1.x) can import the module instead. `gsc_mcp.register(server, prefix)` adds the read tools (names are prefixed, for example `gsc_list_sites`) and returns how many it added. `gsc_mcp.register_writes(server, gate, prefix)` adds the two write tools; `gate("default")` is called before every confirmed write and returns `None` to allow it or an error dict that the tool returns as the result, after the same PII scrubbing as every other output. The module declares `WRITE_CONTRACT = 2`, and `register_writes` raises `TypeError` when `gate` cannot take that one argument. `gsc_mcp.credentials_present()` says whether any credential source exists without a network call. Works with `mcp>=1.28.1,<3`.

| Tool | What it does | Scope or key |
| --- | --- | --- |
| `list_sites` | Search Console properties the credentials can access, with permission level | `webmasters.readonly` |
| `search_analytics` | Clicks, impressions, CTR and position by dimension, with filter, explicit dates, paging and an optional previous-period comparison (aggregate totals only) | `webmasters.readonly` |
| `compare_periods` | Two equal-length periods by query, page, country, device or search appearance, with per-row deltas for clicks, impressions, CTR and position; final data only | `webmasters.readonly` |
| `inspect_url` | URL Inspection for one URL: index status, canonical, last crawl, rich results | `webmasters.readonly` |
| `list_sitemaps` | Submitted sitemaps with error and warning counts, worst first | `webmasters.readonly` |
| `page_speed` | PageSpeed Insights (`source=psi`), CrUX snapshot (`crux`) or CrUX weekly history (`crux_history`), for a URL or its origin | `PAGESPEED_API_KEY` |
| `crux_history` | CrUX history of LCP, INP and CLS p75 for an origin (`https://example.com`) or a URL (anything with a path), 25 weekly periods | `PAGESPEED_API_KEY` |
| `structured_data` | JSON-LD checks for one public URL or a bounded sitemap sample | none (fetches public pages) |
| `submit_sitemap` (write) | Submits 1 to 10 sitemaps after a dry run, one confirm token for the list | `webmasters` |
| `delete_sitemap` (write) | Removes a sitemap from the Sitemaps report after a dry run; `destructiveHint` is set | `webmasters` |

**Authentication.** The read tools call `gsc_auth.get_credentials(write=False)`, so they use `GOOGLE_APPLICATION_CREDENTIALS`, the gcloud ADC file (`python scripts/gsc_auth.py --adc` prints the command) or `~/.claude/gsc-credentials.json`, in that order, and request only `https://www.googleapis.com/auth/webmasters.readonly`. `delete_sitemap` reads the entry with the same credentials and sends the delete with `get_credentials(write=True)`, which needs `https://www.googleapis.com/auth/webmasters`; `python scripts/gsc_auth.py --adc --write` prints the sign-in command. Credentials signed in with the read-only scope get `auth_required` or `permission_denied` from it, with a hint naming the missing scope. A failure returns `{"error": ..., "hint": ...}` with one of `auth_required`, `permission_denied`, `quota_exceeded`, `invalid_argument`, `not_found`, `conflict` or `upstream_error`; credentials and tokens never appear in results, hints or logs.

**Writes.** A `delete_sitemap` call without `confirm` sends nothing: it reads the entry (`sitemaps.get`) and returns it with a 32-character `confirm` token valid for 10 minutes. The identical call with that token sends one `sitemaps.delete`, which this module never retries. The underlying HTTP library (httplib2) can resend a request on a stale or dropped connection, and that is not disabled here. A token works once and only for the same arguments; if the entry's `lastSubmitted` changed in between, the result is `conflict` and nothing is sent. A refused gate keeps the token. A timeout or server error on the delete is reported as possibly applied, so call `list_sitemaps` before trying again; whenever the delete request was sent, the property's cached sitemap list is dropped first, so that call reads fresh data. A credential refresh failure happens before anything is sent: it returns `auth_required` and keeps the token. Each confirmed write logs one line, `gsc write delete_sitemap <property> outcome=<ok or category>`. A `submit_sitemap` call without `confirm` reads the property's sitemap list live (`sitemaps.list`, not the cache) and returns each URL with its current entry, or `null` when it is not submitted yet, plus one token for the whole list. The confirmed call sends one `sitemaps.submit` per URL in order, never retried, and stops at the first failure: the result carries the error with `submitted`, `failed_url` and `not_attempted`. If any listed entry's `lastSubmitted` changed in between, the result is `conflict` and nothing is sent. It logs `gsc write submit_sitemap <property> outcome=<ok or category>`.

**PageSpeed and CrUX use an API key, not the OAuth token.** Set `PAGESPEED_API_KEY` in the environment of the process that runs the tools to a Google API key from a Cloud project with the PageSpeed Insights API and the Chrome UX Report API enabled. The key is sent as the `key` query parameter, those tools then do no credential lookup, and the key never appears in output, errors, logs or cache entries. Without it, `page_speed` and `crux_history` return `auth_required` with this instruction when Google refuses the OAuth token. `credentials_present()` does not count the key. The same variable works for `gsc_psi.py` and `gsc_crux.py` on the command line.

**Quotas and bounds.**

| Source | Limit |
| --- | --- |
| URL Inspection | 2,000 inspections per day and 600 per minute per site; never retried |
| Search Analytics, sites, sitemaps | One retry for transient read errors; writes are never retried; quotas are shared with other clients |
| PageSpeed Insights, CrUX | Own API quotas, charged to the key's project; no retry. PSI can take up to a minute, and the raw Lighthouse payload is not returned |

Aggregate CLI `--compare-previous` and MCP `search_analytics(compare_previous=true)` return two aggregate responses. `requests_complete: true` means both requests returned (possibly from cache). `date_coverage: "unverified"` means those totals cannot establish which Pacific dates contributed. Final data excludes unfinished data. With two final rows, `comparison_status: "provisional"` labels every value in `changes`, including zero. An absent row gives `unavailable`; two rows requested with nonfinal data give `partial_data_possible`. Both statuses leave `changes` empty. MCP reports `complete: false` for this aggregate mode. The separate grouped MCP `compare_periods` tool uses the row-limit and key-matching rules below.

List-style tools take `limit` (`list_sites` 100 of 500, `search_analytics` and `compare_periods` 100 of 500 rows per period, `list_sitemaps` 100 of 200, `page_speed` CrUX history 25 of 40 periods, `structured_data` 10 of 25 sampled URLs) and return `rows_returned` and `complete`. Search Console returns top rows, not an exhaustive export; in `compare_periods` a row missing from one period has null values and deltas there, not zeros. Keys are compared after PII redaction, so a key that was redacted or that repeats within a period is never joined: those rows are listed per period with `ambiguous_key` and null deltas, and `complete` is false. Results are cached for 15 minutes under `~/.claude/gsc-cache`, so that directory must be writable. `structured_data` fetches pages from the machine running the server. Every connection it opens, including each redirect hop, child sitemap and sampled page, resolves the host once, refuses unless all answers are public (global) addresses (IPv4-mapped and NAT64 `64:ff9b::/96` answers are judged by their embedded IPv4 address), and connects to the validated address while keeping the hostname for TLS. Only HTTP and HTTPS are spoken and proxy settings are ignored.

## Tests

```bash
python -m ruff check scripts/
python -m pytest scripts/ -q
```

CI runs on Python 3.10–3.13. Tests mock Google and external services and use temporary caches. Coverage includes auth, property normalization, query building, sitemap operations, audit orchestration, report rendering, benchmark comparisons, PII scrubbing and structured-data checks. Live sitemap writes are not part of this suite. See the [release verification](docs/VERIFICATION.md).

## Repository map

| Path | Purpose |
| --- | --- |
| [scripts/](scripts/) | API adapters, site checks, report rendering and tests |
| [agents/](agents/), [skills/](skills/) | SEO specialists and `/gsc` routing |
| [examples/demo/](examples/demo/) | Synthetic inputs and a reproducible report |
| [docs/](docs/) | Setup, releases and verification |

## Releases

**[v0.2.2](https://github.com/arcbaslow/google-search-console-agent/releases/tag/v0.2.2)** - see the [release notes](docs/RELEASE_NOTES.md) for this release and the [changelog](CHANGELOG.md) for project history.

GitHub Releases include downloadable artifacts and checksums. Package-registry publication is a separate, opt-in workflow; a GitHub release does not imply that the same version is available on PyPI or npm. Maintainers can follow the [release guide](docs/RELEASING.md).

## Roadmap

The [evidence-backed roadmap](docs/ROADMAP.md) covers the scoped maintenance pass, API and service research, deferred proposals and verification limits. Local results are recorded in [verification](docs/VERIFICATION.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), run the checks above, and include a minimal reproduction for bugs. Report vulnerabilities through [SECURITY.md](SECURITY.md).

## Related tools

| Project | Use it for |
| --- | --- |
| [Google Ads Agents](https://github.com/arcbaslow/google-ads-agents) | Paid media audits, tracking checks and reviewed changes. |
| [Google Analytics Agent](https://github.com/arcbaslow/google-analytics-agent) | GA4 data quality, funnels and property management. |
| [Meta Ads Agents](https://github.com/arcbaslow/meta-ads-agents) | Campaign performance, creative fatigue and event health. |
| [GTM Diff](https://github.com/arcbaslow/gtm-diff) | Review the changes in your Google Tag Manager exports. |
| [Figma Taxonomy Gen](https://github.com/arcbaslow/figma-taxonomy-gen) | Turn interactive designs into a reviewable tracking plan. |

Maintained by [Good Labs](https://goodlabs.kz) - measurement implementation, tracking plans and analytics audits.

## License

[MIT](LICENSE) © Dilshat Rakhimov. This is an independent project; it is not an official product of the platform vendors.
