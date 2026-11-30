# Installation

`vibe-to-reqs/` is a portable agent skill. Its `SKILL.md` contains the workflow, and the Python helper uses only the Python standard library. Install the folder in the skill/rules location recognized by your agent:

- **Codex:** copy `vibe-to-reqs` into `~/.codex/skills/` (or `$CODEX_HOME/skills/`). Invoke it by name or let Codex select it when relevant.
- **Claude Code:** copy it into `.claude/skills/vibe-to-reqs/` in a project or `~/.claude/skills/vibe-to-reqs/` for your user. Claude Code loads the `SKILL.md` instructions as a skill.
- **Cursor:** place the instructions in `.cursor/rules/vibe-to-reqs.mdc` or your configured project rules. Copy the reference and script directories alongside it if you want CSV and Excel serialization; update the reference link if files are moved. Cursor rule loading and frontmatter conventions may vary by version, so use the format supported by your installed version.

For a local checkout, invoke the agent with the folder's `SKILL.md` as context if it does not discover skills automatically. The CSV helper requires Python 3.9 or later and can run from any directory:

```sh
python3 /path/to/vibe-to-reqs/scripts/requirements_to_csv.py requirements.json --output requirements.csv --excel requirements.xlsx --source "session-2026-11-30"
```

The script creates output directories as needed, creates headers for new files, and synchronizes matching `req_id` records in existing compatible CSV and Excel files created by this serializer. By default it writes `requirements.csv` and `requirements.xlsx` in the current directory.
