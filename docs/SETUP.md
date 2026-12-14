# Setup

The default auth path uses Google's own ADC flow through gcloud. You do
not need to create a Cloud OAuth client of your own. The fallback path
(client-secret JSON) is only there for environments where gcloud cannot
be installed.

## 1. Install gcloud

[Cloud SDK install docs](https://cloud.google.com/sdk/docs/install). On
macOS via Homebrew: `brew install --cask google-cloud-sdk`. On Windows:
download the installer from the Cloud SDK page.

Verify:

```
gcloud --version
```

## 2. Enable APIs on any Cloud project you have access to

The project doesn't need to be dedicated to this plugin. User ADC
needs a "quota project" to bill API calls against.

```
gcloud config set project <PROJECT_ID>
gcloud services enable searchconsole.googleapis.com \
                       pagespeedonline.googleapis.com \
                       chromeuxreport.googleapis.com
```

## 3. Install Python deps

The fastest path is [`uv`](https://github.com/astral-sh/uv):

```
uv venv
uv pip install -r scripts/requirements.txt
```

Or plain `pip`:

```
python -m venv .venv
source .venv/bin/activate              # or .venv\Scripts\Activate.ps1 on Windows
pip install -r scripts/requirements.txt
```

For PDF report rendering (optional - markdown is the default):

```
pip install -e ".[pdf]"
```

For development (running tests, lint):

```
pip install -e ".[dev]"
```

## 4. Authenticate (default path: gcloud ADC)

For read-only analysis:

```
gcloud auth application-default login \
  --scopes=https://www.googleapis.com/auth/webmasters.readonly,\
https://www.googleapis.com/auth/cloud-platform
```

For sitemap and site CRUD, include the `webmasters` write scope:

```
gcloud auth application-default login \
  --scopes=https://www.googleapis.com/auth/webmasters,\
https://www.googleapis.com/auth/cloud-platform
```

Set the quota project:

```
gcloud auth application-default set-quota-project <PROJECT_ID>
```

Verify the plugin can resolve credentials:

```
python scripts/gsc_auth.py --check
python scripts/gsc_auth.py --sites
```

If you forget the gcloud command, the plugin can print it:

```
python scripts/gsc_auth.py --adc          # read scope
python scripts/gsc_auth.py --adc --write  # write scope
```

PSI and CrUX adapters send a Google API key as the `key` query parameter when
`PAGESPEED_API_KEY` is set (read at call time, never written to output, logs or
cache). Without it they send a bearer token from the same credential resolver.
Project enablement, quota attribution and scope compatibility were not verified
live by this repo's checks; see the authentication review in docs/ROADMAP.md
before assuming a GSC login covers both services.

## 5. Confirm property ownership

GSC's API only returns data for properties the authenticated Google
account has at least Restricted access to. Add yourself as a user in
the Search Console UI (Settings → Users and permissions) before
running the audit.

## 6. Try a single command

```
python scripts/gsc_data.py --site example.com --queries --days 7 --rows 25 --json
```

If queries come back, you're set.

## 7. Run the full audit

From any runtime (Codex, Gemini CLI, plain shell):

```
python scripts/gsc_audit.py --site example.com --output audit.md
```

The driver runs context → search analytics → CTR-curve → sitemap
health → Core Web Vitals (CrUX) in parallel, then renders a markdown
report (`--format md`, default) with benchmark verdicts attached to
quantified findings. Pass `--format html` or `--format pdf` for the
other renderings.

From inside Claude Code:

```
/gsc audit example.com
```

This invokes the same deterministic driver. Specialist agents can interpret
individual outputs separately; the audit skill does not delegate them.

## 8. Inspect benchmarks

```
python scripts/gsc_benchmarks.py --list
python scripts/gsc_benchmarks.py --compare lcp_p75_ms 3200
python scripts/gsc_benchmarks.py --ctr-curve
python scripts/gsc_benchmarks.py --compare ctr_position 3.1 --observed 0.048 --impressions 8200
```

CWV thresholds match Google's official Core Web Vitals report bands.
FCP and TTFB are diagnostics, listed separately from the three Core Web
Vitals. The CTR curve is a legacy heuristic with unverified composite
provenance, not a forecast. Comparisons include `benchmark_basis`. Review
SERP features, intent, device and brand mix before proposing a rewrite.
The raw `--ctr-curve` table keeps its existing shape and numeric values.

## Fallback: BYO OAuth client

If you cannot install gcloud (CI without sudo, locked-down workstation),
register your own Cloud OAuth client and feed it to the plugin:

1. Open [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project, or pick an existing one
3. APIs & Services → Library: enable the Search Console API,
   PageSpeed Insights API, and Chrome UX Report API
4. APIs & Services → Credentials → Create Credentials → OAuth client ID
5. Configure the OAuth consent screen (External or Internal). Add
   yourself as a test user.
6. Application type: Desktop app
7. Download the JSON credentials file
8. Authenticate the plugin:

```
python scripts/gsc_auth.py --oauth --client-secret-file /path/to/client_secret_xxx.json
```

For write scope, add `--write`:

```
python scripts/gsc_auth.py --oauth --write --client-secret-file /path/to/client_secret_xxx.json
```

Credentials stored at `~/.claude/gsc-credentials.json` with file mode
0600 on POSIX. Refresh tokens expire after 6 months of inactivity or
if revoked.

## Troubleshooting

**`403 Forbidden` from Search Console API**

The authenticated account does not have access to the property.
Verify in Search Console UI → Settings → Users and permissions.

**`403 PERMISSION_DENIED: User does not have serviceusage.services.use`**

Quota project not set or the account lacks permission on it. Run
`gcloud auth application-default set-quota-project <PROJECT_ID>`
against a project you own.

**CrUX returns `no_data`**

The origin or URL has insufficient Chrome traffic. CrUX is
field-aggregated; small or new sites are below the inclusion threshold.
For per-URL synthetic data on those pages use PageSpeed Insights
instead.

**PSI takes 30+ seconds per URL**

Normal. Each call is a fresh Lighthouse run on Google's infrastructure.
Cache to disk between repeated invocations - the script does this
automatically with a 15-minute TTL.

**Quota exceeded on URL inspection**

URL Inspection is the heaviest GSC endpoint: 2,000 calls/day,
600/minute per property. Use the audit driver for breadth and reserve
URL inspection for targeted single-URL diagnostics.

## Confirming writes

Direct CLI and Python sitemap/site writes print resolved targets to stderr
and ask `Apply? [y/N]`. Only `y` executes the request. No answer cancels;
there is no `--yes` option. Agent users must answer the same prompt.

## Observatory API

The page-experience adapter uses the synchronous Mozilla Observatory v2
[scan endpoint](https://developer.mozilla.org/en-US/observatory/docs/faq).
It makes one POST and does not poll. Results are public, and the service
returns cached scans within its cooldown. Header grades describe security
posture and do not prove a ranking effect.

## SSL Labs use and timeouts

SSL Labs requests send the host to Qualys servers. Use only with the site
owner's permission. Commercial use requires Qualys permission; see the
[API terms](https://www.ssllabs.com/downloads/Qualys_SSL_Labs_Terms_of_Use.pdf).
The adapter displays these terms and `info` messages before assessment.

Polling is scheduled within 120 seconds using a monotonic clock and socket
timeouts capped to the remaining budget. urllib timeouts are socket-level,
so a slowly streaming response may exceed the wall-clock budget. Incomplete
scans return an explicit timeout error, not a grade. 429/503/529 responses
return retry hints without automatic retries. `--no-cache` starts one fresh
scan in single or combined mode. A failing source does not discard the
other results.

## Partial audit output

An unexpected adapter failure is recorded under that source while successful
workers are retained. Security-source errors appear as unavailable findings.
The driver still omits URL Inspection. Confidence drops to low for a failed
search worker; other existing confidence rules are unchanged.

Sitemap error and warning counts are compared numerically, including Google API string values such as `"0"`; a zero count does not produce a finding.

For URL-prefix properties, the audit derives CrUX origins from scheme and authority only. Domain-rank comparisons use the exact hostname, not the property path or a suffix match. Search Console requests keep the original property.

Use `--history --periods 40` for the maximum history; default remains 25.
Periods are overlapping 28-day aggregates sampled weekly. `ALL_FORM_FACTORS`
omits the wire filter. Missing p75 values are null, not zeros. Only LCP,
INP and CLS determine the Core Web Vitals pass; FCP/TTFB are diagnostics.

## Structured-data report limits

The local JSON-LD check reports `unchecked` for unknown or contextual types
and `unsupported` for retired FAQPage/HowTo rich results. It cannot guarantee
Google eligibility. `urls_analyzed` counts successful fetches; compare that
with `urls_attempted` and `fetch_failures` before interpreting coverage.
Invalid JSON remains visible in the block verdict rollup. See the
[structured-data command](../skills/gsc/commands/structured-data.md).

## Domain request limits

`gsc_backlinks.py --api-key` applies to both `--domain` and `--compare`,
without changing the environment. Open PageRank requests above 100 domains
return `too_many_domains` before sending; the adapter never silently drops
domains or automatically batches requests. Tranco can still provide rows.

## Independent domain sources

A Tranco failure returns `tranco_band: unavailable` and `tranco_error`,
not `outside_top_1m`. Open PageRank results remain available, and Tranco
results remain available if Open PageRank fails. The audit checks both
sources even without competitors, reports unavailable sources, and matches
the primary domain exactly when comparing ranks.

Open PageRank uses the current POST API and a newly issued OPR key.
Legacy environment keys are never transferred to the new host.
See [the roadmap](ROADMAP.md) for endpoint and terms evidence. Tranco data
has upstream attribution and license conditions; downloaded lists are not
covered by this repository's MIT license.

## Raw PageSpeed diagnostics

`gsc_psi.py --url https://example.com --raw --json` includes the full PSI
response under `raw`, with audits at `raw.lighthouseResult.audits`. Default
output remains compact. The flag changes output only: the existing cache
already stores the complete response. Review raw URL/page content before
sharing it. Missing CrUX field data does not imply a passing field result.

## Explicit Search Analytics pages

Use `gsc_data.py --site example.com --queries --rows 100 --start-row 100`
for one request starting at the zero-based offset. `--start-row` defaults to
0 and applies to every query mode. The adapter validates nonnegative integer
offsets and row limits of 1-25,000 before authentication. `--rows` controls
queries, pages, countries and custom reports; devices, appearance and time
series retain their existing wrapper limits.

There is no automatic pagination. Search Console returns top rows and does
not guarantee an exhaustive export; offsets alone do not change that.
This flag never calls URL Inspection.

Each unavailable page-experience source produces one failure finding; a failed header probe is not counted again by the combined error summary.

## Search Analytics redaction

The display/cache scrubber redacts mixed literal and percent-encoded email
and phone-like identifiers even when a redaction marker is already present.
Cache hits are rechecked and repaired on access without a new API call;
unchanged entries keep their existing lifetime. This does not sweep old
cache files or anonymize raw PSI, inspection or other adapter payloads.
Keep request targets separate from redacted display values.

## JSON cache consistency

Shared JSON cache writes serialize to a temporary file in the cache directory
and atomically replace the entry after closing it. A failed serialization or
replacement leaves the previous entry intact. Missing, expired, invalid-JSON
and invalid-UTF-8 entries are cache misses; permission and write failures
remain errors. The 15-minute TTL is unchanged. This applies to the shared
JSON cache, not the separate Tranco CSV cache.

## Inventory cache after writes

Empty site and sitemap lists are valid cache hits. After a successful site
add/delete, the adapter invalidates the site list and that property's sitemap
list. A successful sitemap submit/delete invalidates only that property's
sitemap list. Cancelled or failed API calls leave cached entries unchanged;
unrelated properties and URL Inspection caches are preserved.

All CLI writes still show resolved targets and require `y/N`. The MCP
`submit_sitemap` and `delete_sitemap` tools use a dry run and a single-use
confirm token instead; show the dry run to the user and wait for their yes.
Both drop that property's cached sitemap list once a request was sent, whatever
the outcome, except when a multi-sitemap submit stops at a later URL before
sending it. If local cache
invalidation fails after the API succeeds, the success status is preserved
with `cache_warning`; surface it and do not repeat the remote write. Cache
invalidation does not guarantee upstream read-after-write consistency or
serialize independent processes that already have a read in flight.

## Calendar trend comparisons

Audit click trends compare equal trailing calendar periods of at least seven
days each. An odd window excludes its earliest day. Output includes period
boundaries and missing-day counts. Missing or partial dates suppress the
percentage and decline finding; absent rows are not silently treated as zero.
A zero-click baseline has no percentage change. These are descriptive
comparisons, not causal diagnoses or seasonality adjustments.

## Search data confidence

Confidence is an availability convention: `medium` normally, `low` after a
search worker/subrequest failure or incomplete calendar-trend coverage.
A High SEO finding alone does not lower confidence. Search errors are also
listed by source under `data.source_errors`. This label does not estimate
sampling, statistical certainty or the quality of other sources.

## Report formats

HTML and PDF include site context, source summaries, benchmark annotations,
source labels and per-agent data, matching the Markdown sections. The audit
passes its overview to all renderers. HTML escapes supplied values and uses
local fonts; PDF rendering needs no font download. Reports contain source
payloads and should be treated as private, regardless of format.

## Sitemap sample bounds

Structured-data sitemap sampling uses XML namespaces and entity decoding,
deduplicates URLs and orders them by SHA-256 for repeatable samples. `--sample`
accepts 1-100. Discovery tries two sitemap names relative to the supplied
property path and follows at most five child files total, one level deep.
DTD/custom entities are rejected. Only URLs within the supplied property are
sampled. `sampling` reports discovered/excluded counts, requests and errors;
it is explicitly non-exhaustive. Fetch coverage remains in `rollup`.

## Explicit dates and fresh search data

`gsc_data.py --start-date YYYY-MM-DD --end-date YYYY-MM-DD` uses inclusive
Search Console PT dates and overrides `--days` (1-500). Without explicit dates the
existing three-day lag remains; `--data-state all` alone does not remove it.
Hourly custom reports require `--dimensions hour --data-state hourly_all`
and both dates. Google limits hourly availability; incomplete-data metadata
is retained verbatim under `metadata`, with `date_timezone` identifying PT.
Missing dates are not zero-filled. Offsets still fetch only one page.

`--compare-previous` is a standalone mode requiring both dates. It makes two
aggregate queries for adjacent equal periods, returning click/impression
percentage changes, CTR percentage-point change and position difference.
It never sums top rows; Python calls also reject grouped/offset inputs. Zero
baselines give null percentages; non-final data suppresses differences.
Aggregate queries cannot establish daily coverage within the requested periods;
check time-series coverage when interpreting recent windows or seasonality.

## Open PageRank key migration

The adapter now calls `https://openpagerank.keywordseverywhere.com/v1/domains/bulk`
with Bearer authentication. Obtain a new `opr_live_` key from the upstream
[dashboard and docs](https://openpagerank.keywordseverywhere.com/docs), then set
`OPENPAGERANK_V1_API_KEY` or pass `--api-key`. `OPENPAGERANK_API_KEY` is ignored;
old DomCop keys are retired. No key is automatically forwarded to the new host.

One request accepts up to 100 entries and disables monthly history. Output
preserves score, domain/host rank scope, release date and quota headers. Missing
domains have null scores; the old integer score remains null. Host results are
matched exactly, with the documented `www` alias. Quota errors retain retry
hints without automatic retries. Scores remain proprietary service output,
not a vendored backlink index. Live authentication has not been tested.

## CrUX diagnostic detail

`gsc_crux.py --diagnostics` preserves all returned metric objects under
`diagnostics.metrics`, for snapshots and history. This includes available
histograms, fractions, LCP image subparts/resource types and round-trip time.
It uses the same single API request; absent metrics stay absent and missing
values become null. History distributions remain aligned to collection
periods. These diagnostics do not add Core Web Vitals or pass/fail thresholds.
Default compact output is unchanged.

## Read transport and quotas

GSC services use separate 60-second socket-timeout transports. Search Analytics
and site/sitemap reads may retry once for transient HTTP 500/502/503/504 or rate
limits, waiting one second by default. A valid Retry-After is honored only if
it fits five seconds; longer/invalid hints return immediately for manual action.
Access denial and explicit daily quota exhaustion are not retried. JSON errors
include HTTP status, category, reasons and the retry hint without raw bodies.
PSI and CrUX expose the same diagnostics but do not automatically retry.

Writes and URL Inspection never use the read retry policy. Authentication
401 replay is disabled on the Google transport; refresh happens before sending
when needed. These socket timeouts are not total wall-time guarantees. Quotas
are shared with other clients; the toolkit does not estimate remaining GSC quota.

## PSI and CrUX quota attribution

PSI and CrUX apply the credential object's authentication headers, including
`x-goog-user-project` when a quota project is configured. Token refresh stays
in memory. This repairs omitted quota attribution; it does not enable APIs,
grant project permissions or prove OAuth scope compatibility. Live scope and
project verification remains an operator task. PSI field CLS scaling remains
unmodified pending an authoritative unit contract.

## Tranco cache consistency

Tranco downloads are size-bounded (50 MB archive, 100 MB CSV), checked for
valid nonempty rank rows, and atomically replace the previous CSV. Failed
replacement preserves the old file. The in-memory index reloads when the
CSV's timestamp or size changes; a corrupt or empty list is unavailable,
not evidence that a domain ranks outside the list. Weekly refresh is unchanged.
Independent processes are not locked together and may download concurrently.

## Report privacy boundary

`gsc_audit.py --redact` and `gsc_report.py --redact` apply best-effort email,
phone and denied-key redaction to a copy of report data, including context,
findings and raw sections, before rendering. Audit JSON is covered too.
Requests always use the exact original property/URL; display redaction never
changes a request target or cache identity. Default output remains unchanged.

This is not anonymization: names, arbitrary identifiers, unknown encodings and
sensitive page content can remain. Review reports before sharing. Existing and
new adapter caches retain their documented raw-data contracts; this flag does
not purge or rewrite them. PSI/CrUX/Search Analytics `--no-cache` can avoid
cache use for targeted calls. Historical cleanup remains a separate proposal.

## Domain diagnostics in CLI output

Both single-domain and comparison output retain Open PageRank error type,
retry hint and quota headers when the API fails. Rank lookup targets use the
normalized hostname, removing ports and paths; original Search Console
properties are not changed.

## Invalid benchmark values

CWV comparisons reject negative, nonnumeric, boolean and nonfinite values with
`invalid_metric_value`. Invalid values receive no band or verdict. Reports
retain the finding and continue benchmarking valid findings from other sources.
