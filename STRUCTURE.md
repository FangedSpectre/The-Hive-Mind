# Repository Structure

This document describes the top-level layout and the purpose of each major area.

## Top-level layout

- `.github/` — project area
- `bots/` — project area
- `docs/` — project area
- `hive/` — project area
- `tests/` — project area
- `.gitignore` — project file
- `pyproject.toml` — project file
- `README.md` — project file

## Organization rules

- Keep implementation under one clearly named source area.
- Keep runnable examples and documentation separate from production code.
- Keep tests beside or in a dedicated `tests/` directory.
- Prefer small, domain-focused modules over large mixed-purpose files.
