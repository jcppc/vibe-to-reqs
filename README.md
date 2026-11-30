# Vibe to Requirements Skill

An agent skill for capturing explicit and implicit requirements during vibe-coding sessions. It preserves evidence and confidence, identifies the user when possible, and synchronizes a CSV and Excel workbook as requirements change.

## Contents

- [`vibe-to-reqs/SKILL.md`](vibe-to-reqs/SKILL.md): agent workflow.
- [`vibe-to-reqs/scripts/requirements_to_csv.py`](vibe-to-reqs/scripts/requirements_to_csv.py): JSON-to-CSV and Excel (`.xlsx`) serializer.
- [`vibe-to-reqs/references/csv-schema.md`](vibe-to-reqs/references/csv-schema.md): canonical columns and values.
- [`INSTALLATION.md`](INSTALLATION.md): installation guidance for Codex, Claude Code, and Cursor.
- [`USER-MANUAL.md`](USER-MANUAL.md): usage instructions and example input.

The serializer requires Python 3.9+ and has no third-party dependencies. See the manuals to get started.
