# AGENTS.md

Instructions for agents working with `google-search-console-agent`. Claude Code and Gemini CLI import
this file from `CLAUDE.md` and `GEMINI.md`.

## What this project is

A multi-agent toolkit for Google Search Console plus PageSpeed Insights and the Chrome UX Report. The
interface is the Python scripts under `scripts/`, which work the same on every runtime. `skills/` and
`agents/` are Claude Code sugar over them.

- [docs/COMMANDS.md](docs/COMMANDS.md): every command, read and write. `--help` lists all flags.
- [docs/BEHAVIOR.md](docs/BEHAVIOR.md): limits, caching, retries, report privacy (`--redact`), and what
  each check does not prove. Read the matching section before interpreting a result, sharing a report
  or changing an adapter.

## Authentication (do this first)

The user authenticates once via gcloud Application Default Credentials. Never ask for a Cloud OAuth
client unless they cannot install gcloud.

```
python scripts/gsc_auth.py --check          # verify creds resolve
python scripts/gsc_auth.py --adc            # print the gcloud command if not authed
python scripts/gsc_auth.py --adc --write    # same, with webmasters write scope
python scripts/gsc_auth.py --sites          # list accessible properties
```

If `--check` fails, show the output of `--adc` (`--adc --write` for sitemap and site writes) and stop
until the user has run it. PSI and CrUX use `PAGESPEED_API_KEY` when it is set; a working GSC login
does not mean those two APIs work.

## Analysis

1. No property given: run `--sites` and ask which one.
2. Broad audit: `python scripts/gsc_audit.py --site X --output audit.md`. It runs the adapters in
   parallel and defaults to markdown.
3. Targeted question: call the one matching script with `--json`.
4. Finish with a prioritized action plan: Critical > High > Medium > Low.

A Core Web Vitals finding carries `metric` and `metric_value`, so the reporter can add the verdict:

```json
{"severity": "High", "title": "LCP in poor band",
 "detail": "...", "metric": "lcp_p75_ms", "metric_value": 4350}
```

## Reading results

- Search Console returns top rows, not an exhaustive export: never sum them into a total.
- A failed source, missing date or failed fetch is unavailable, not clean or zero.
- The position-CTR curve is an unverified heuristic: no promised clicks, and no title defect from the
  curve alone.
- JSON-LD verdicts are field checks, not rich-result eligibility. Security-header grades do not
  establish a ranking effect.
- URL inspection is limited to 2,000 a day per property: never loop over many URLs.
- Run SSL Labs only against hosts the user is authorized to assess.

## Writes

`gsc_admin.py` prints the resolved property and feedpath, then asks `Apply? [y/N]` for every sitemap
and site write. There is no bypass flag: show the user the prompt, never pipe an answer or chain
writes.

Over MCP, `submit_sitemap` and `delete_sitemap` start with a dry run. Show it to the user and wait for
their yes before repeating the call with the confirm token, one write at a time. The token is not an
approval.

## Style

- No marketing copy or emoji in output or commits.
- Short imperative commit messages, sentence case acceptable. No `feat:` / `fix:` / `chore:`
  prefixes, no `Co-Authored-By:` trailers, no `Generated with...` footers.
