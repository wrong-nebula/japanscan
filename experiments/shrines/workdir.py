"""Durable working-folder location for the shrines pipeline.

Scripts used to hardcode a macOS temp folder (`/private/var/folders/.../T/opencode`), which the OS
wipes. Everything now lives under `WORK_BASE`:
  - default: `<repo>/data/work` (gitignored, survives reboots)
  - override: set `PALIMPSEST_WORK_BASE` (e.g. a mounted Google Drive folder on Colab workers)

`WORK_BASE / "palim_r6_work"` replaces the old `.../opencode/palim_r6_work` WORK_DIR.
"""
from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_BASE = Path(os.environ.get("PALIMPSEST_WORK_BASE", str(REPO_ROOT / "data" / "work")))
WORK_BASE.mkdir(parents=True, exist_ok=True)
