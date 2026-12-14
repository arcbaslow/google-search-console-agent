# GEMINI.md

@./AGENTS.md

## Gemini CLI

Activate the toolkit's skill with `activate_skill`, then follow the command table in
`skills/gsc/SKILL.md`. When a skill names a Claude Code tool, use the Gemini one:

| Claude Code tool | Gemini equivalent |
|------------------|--------------------|
| `Bash` | `run_shell_command` |
| `Read` | `read_file` |
| `Edit` | `replace` |
| `Write` | `write_file` |
| `Grep` | `search_file_content` |
| `Glob` | `glob` |
