# Changelog

## Unreleased

- Breaking for plugin users: the plugin ships one skill, `gsc`. The separate `gsc-*` skills are now files under `skills/gsc/commands/`, so direct commands such as `/gsc-audit` are gone; use `/gsc audit`.

- `AGENTS.md` is a short shared guide that `CLAUDE.md` and `GEMINI.md` import. The command tables moved to `docs/COMMANDS.md` and the behaviour notes to `docs/BEHAVIOR.md`.

- Legacy OAuth credentials saved with only a refresh token no longer fail with `KeyError: 'token'`; the first call fetches an access token and stores it.

- The host gate is called as `gate("default")`, the key of the connector's Search Console write window. `WRITE_CONTRACT = 2`; `register_writes` raises `TypeError("gate must accept the key")` for a gate that cannot take one argument.

- Add the write tool `submit_sitemap`: 1 to 10 sitemap URLs, a dry run that reads the live sitemap list and one confirm token for the list. The confirmed call submits the URLs in order, never retries, and stops at the first failure with `submitted`, `failed_url` and `not_attempted`; a changed `lastSubmitted` on any listed entry is `conflict`.

- `delete_sitemap` keeps `cache_warning` on every HTTP failure. A 400, 404 or 429 after the request was sent used to drop it, so a failed cache invalidation went unreported.

## [0.3.0] - 2026-11-10

- Add an MCP tool set (`gsc-mcp`, `scripts/gsc_mcp.py`, optional `mcp` extra). `register(server, prefix)` adds eight read tools: list sites, Search Analytics with previous-period comparison, URL Inspection, sitemaps, PageSpeed/CrUX, JSON-LD checks, `compare_periods` (two equal-length periods with per-row deltas, final data only) and `crux_history` (CrUX Core Web Vitals history for a URL or origin). They request only the read-only scope, outputs are bounded and scrubbed, and failures come back as structured errors. Structured-data fetches go through an opener that connects only to validated public addresses on every redirect hop and sitemap fetch; the `gsc_structured_data` fetch functions take an optional `opener` argument and behave as before without it. `compare_periods` never joins rows whose keys were redacted as personal data.

- Add `register_writes(server, gate, prefix)` with one write tool, `delete_sitemap`: a call without `confirm` reads the sitemap entry and returns a single-use token, the identical call with the token sends the delete. It needs the `webmasters` scope; a missing scope or permission comes back as `auth_required` or `permission_denied` naming the scope. This module never retries the delete, and drops the cached sitemap list whenever the request was sent.

- Add optional API-key authentication to PSI and CrUX through the `PAGESPEED_API_KEY` environment variable, read at call time: the key is sent as the `key` query parameter with no credential lookup, and never appears in output, errors, logs or cache entries. Without the variable behaviour is unchanged.

- Document the remaining roadmap dispositions, concrete deferred designs and verification limits; refresh command guidance.

- Reject grouped or offset inputs to Python period comparisons and disclose that aggregate queries do not verify daily coverage.

- Reject invalid Core Web Vitals values without assigning a performance band or interrupting report rendering.

- Preserve Open PageRank quota diagnostics in domain CLI results and normalize rank lookup hostnames consistently.

- Add best-effort report redaction after data retrieval, preserving exact request targets and raw cache contracts.

- Replace Tranco CSV caches atomically, reject malformed downloads, and refresh the in-memory index after file changes.

- Apply Google credential headers to PSI and CrUX so configured quota-project attribution is preserved.

- Set explicit Google socket timeouts, add bounded retries for eligible reads, and expose quota/access diagnostics without retrying writes or URL Inspection.

- Expose optional CrUX distributions, LCP subparts and other available metrics with --diagnostics for snapshots and history.

- Migrate Open PageRank to its current POST API using newly issued keys, preserving host scores and quota headers without transferring legacy environment keys.

- Add explicit PT date ranges, hourly Search Analytics with partial-data metadata, and equal-period aggregate comparisons.

- Parse sitemap namespaces and entities, deduplicate URLs, make samples repeatable and disclose bounded discovery coverage and errors.

- Include site context, summaries, benchmark verdicts and source data in HTML/PDF reports; escape supplied HTML values and remove remote font loading.

- Base audit confidence on search availability and trend coverage, not SEO finding severity; expose partial search errors by source.

- Compare equal calendar periods in audit trends and disclose missing dates instead of splitting returned rows.

- Reuse cached empty inventories and invalidate related site/sitemap lists after successful confirmed writes. Preserve write success with a cache warning if local invalidation fails.

- Write shared JSON cache entries atomically, preserve the previous entry on write failure, and treat malformed JSON or invalid UTF-8 entries as cache misses.

- Redact mixed literal and percent-encoded identifiers in Search Analytics output, and repair affected cached results on access without another API request.

- Avoid counting a failed header probe twice in the combined page-experience action plan.

- Align inspection guidance with the current response fields and deprecations, and document actual authentication and cache-privacy limits.

- Add Search Analytics `--start-row` for a single explicit result page, with local offset and row-limit validation. No automatic pagination or URL Inspection calls are added.

- Add PSI `--raw` to expose complete Lighthouse diagnostics while keeping default CLI output compact. Add direct mocked request, cache, error and authentication tests.

- Preserve independent Tranco/Open PageRank results on source failure, distinguish unavailable ranks from outside-list ranks, and check both sources in single-domain audits with exact competitor-domain matching. Document the pending Open PageRank migration.

- Honor the Open PageRank key override in comparison mode without mutating the environment, and reject requests over 100 domains instead of silently truncating them.

- Fix the position-20 CTR lookup and disclose the curve's unverified heuristic basis. Separate FCP/TTFB diagnostics from Core Web Vitals in the metric list and remove unsupported CTR outcome claims.

- Correct structured-data field requirements, mark retired and unchecked types, count invalid JSON, and separate failed fetches from markup coverage. Local verdicts no longer claim Google rich-result eligibility.

- Correct all-form-factor CrUX requests, accept 1-40 history periods and emit JSON null for missing p75 values; add direct mocked adapter coverage.

- Derive valid CrUX origins and exact domain-rank targets from URL-prefix properties.

- Compare sitemap string counts numerically so `"0"` errors no longer produces a false High finding.

- Retain successful audit sections when a worker fails and show unavailable security sources in the action plan.

- Bound SSL Labs polling, display required remote-service notices, preserve source errors and honor `--no-cache` in combined page-experience reports.

- Use Mozilla Observatory v2 `/scan` and its POST response; report invalid, incomplete and failed scans explicitly.

- Require resolved-target confirmation inside every sitemap and site write adapter; refusal or EOF cancels before authentication or API access.

## [0.2.2] - 2026-09-08

### Added

- Distinct SVG banner and project icon, linked CI/release badges, and a screenshot of real output generated from synthetic fixtures.
- Reproducible offline examples, release notes, maintainer release instructions and a verification record.

### Changed

- Reorganized README around installation, first run, example output, supported capabilities and the actual CI checks.
- Corrected installation and capability claims, with explicit distinctions between agent workflows, direct CLI operations and optional integrations.

## 0.2.1 - 2026-08-14

- `scrub_pii` returned any all-digit string unmodified before the phone pass
  ran, so phone numbers, card numbers and national IDs reached the on-disk
  cache verbatim.
- `PHONE_RE` matched on length rather than digit count, so `2026-08-14`
  redacted to `[phone-redacted]` - every value in the GSC `date` dimension,
  meaning a cached time series came back with its dates destroyed. Redaction
  now requires nine real digits.
- Dots added to the phone separator class, and values are also checked
  percent-decoded since GSC returns page dimensions encoded.
- Ruff lint selection pinned. A re-run of CI reported 55 findings with no code
  change after ruff's implicit defaults widened, and lint runs before tests.
- The adapter modules are actually packaged now; `py-modules = []` meant a
  built wheel contained no importable code.
- Release workflow, Dependabot, and a version-consistency test.

## 0.2.0

- Add `gsc_backlinks.py` - domain-authority adapter combining Open
  PageRank (optional free API key) and Tranco top-1M (no key,
  weekly-refreshed local cache). Surfaces how authoritative a domain
  is vs competitors. Common Crawl noted as a future direction for the
  literal link graph.
- Add `gsc_page_experience.py` - Mozilla HTTP Observatory + SSL Labs +
  a local security-headers probe. Grades HSTS, CSP, Referrer-Policy,
  Permissions-Policy, X-Content-Type, X-Frame-Options, plus full TLS
  configuration. All sources free, no API keys.
- Add `gsc_structured_data.py` - local JSON-LD parser and Schema.org
  required-field validator. Site-wide rich-results audit (sitemap
  sample mode) and per-URL deep dive. Complements `gsc-url-inspect`
  which is quota-heavy and one URL at a time.
- Wire the three new agents into the audit driver. `structured-data`
  is always-on; `backlinks` (Open PageRank polling + Tranco lookup)
  and `page-experience` (Observatory + SSL Labs polling) are opt-in
  via `--with-backlinks` / `--competitors` and `--with-page-experience`.
- New skills: `gsc-backlinks`, `gsc-page-experience`,
  `gsc-structured-data`. New agents: matching `agents/gsc-*.md`.
- 47 new tests across the three new modules.

## 0.1.0

- Initial scaffold and v0.1 feature set.
- Auth via gcloud Application Default Credentials with OAuth installed-
  app fallback. No user-registered OAuth client required for the default
  path. Quota project setter included.
- Search Analytics adapter: top queries, top pages, devices, countries,
  search appearance, time-series, custom multi-dimension reports,
  filter parser.
- Sites + Sitemaps + URL Inspection adapter (`gsc_admin.py`). Sitemap
  CRUD plus site CRUD are write operations that require the
  `webmasters` scope.
- Chrome UX Report adapter (`gsc_crux.py`): origin-level snapshots and
  25-week weekly history for LCP, INP, CLS, FCP, TTFB. URL-level data
  for high-traffic pages.
- PageSpeed Insights adapter (`gsc_psi.py`): per-URL Lighthouse pass
  with category scores, lab metrics, field metrics (when CrUX has data
  for the URL).
- Benchmark engine (`gsc_benchmarks.py`): Google's official CWV
  thresholds + a 2024 composite organic CTR-by-position curve.
- One-command audit driver (`gsc_audit.py`) that orchestrates context
  → search analytics → CTR-curve → sitemap health → Core Web Vitals
  in parallel and renders the markdown report.
- Markdown audit renderer (`gsc_report.py`) plus HTML and PDF outputs.
  No emoji in the markdown output.
- Multi-runtime instruction files: `AGENTS.md` (Codex), `GEMINI.md`
  (Gemini CLI), `CLAUDE.md` (Claude Code).
- Top-level router skill (`skills/gsc/`) plus eight specialist skills:
  audit, search-analytics, ctr-curve, url-inspect, core-web-vitals,
  pagespeed, sitemaps, plus six matching subagent definitions.
