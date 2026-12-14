# CLAUDE.md

@AGENTS.md

## Claude Code

- `skills/gsc/SKILL.md` is the only skill. It exposes `/gsc <command>` and reads the matching file in
  `skills/gsc/commands/`. `audit` runs `gsc_audit.py` directly; for deeper analysis of one dimension
  spawn the matching subagent in `agents/`.
- For a one-off question that maps to a single script flag, run the script through Bash instead of
  spawning a subagent.
