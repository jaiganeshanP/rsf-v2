#!/usr/bin/env python3
"""Automated Alembic Migration-Drift Guard (TC33 / Capability 15).

Executes `alembic check` against the active database and ORM models.
Asserts that there are no unmigrated model changes or missing migration files.
Exits 0 on clean state, 1 on drift.
"""
from __future__ import annotations

import os
import subprocess
import sys

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def main() -> int:
    backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print("[TC33] Running Alembic migration drift check...")

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "check"],
        cwd=backend_dir,
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print("[TC33] PASS: Alembic check verified zero schema drift.")
        print("  - Models and database schema are 100% in sync.")
        return 0
    else:
        print("[TC33] FAIL: Schema drift detected!", file=sys.stderr)
        if result.stdout:
            print(result.stdout, file=sys.stderr)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
