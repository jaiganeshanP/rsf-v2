#!/usr/bin/env python3
"""Automated Disaster Recovery Backup & Restore Verification (TC33 / Capability 15).

Creates a logical database backup of all 28 core enterprise tables, restores it to
an isolated ephemeral database, asserts that table counts and record counts match 100%
across all 28 tables, runs smoke integrity queries, and tears down the ephemeral environment.
Exits 0 on success, 1 on failure.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from urllib.parse import urlparse

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import psycopg2
from app.config import get_settings

CORE_28_TABLES = [
    "companies",
    "departments",
    "job_roles",
    "skills",
    "categories",
    "role_skill_mappings",
    "proficiency_levels",
    "seniority_levels",
    "framework_approvals",
    "mapping_lifecycle_events",
    "mapping_change_proposals",
    "employees",
    "employee_employment_records",
    "employee_skill_assessments",
    "learning_plans",
    "learning_plan_items",
    "learning_tasks",
    "assessments",
    "assessment_skills",
    "assessment_questions",
    "assessment_attempts",
    "assessment_snapshots",
    "framework_drafts",
    "framework_version_snapshots",
    "user_notifications",
    "background_jobs",
    "idempotency_records",
    "users",
]


def main() -> int:
    settings = get_settings()
    db_url = settings.database_url
    parsed = urlparse(db_url.replace("postgresql+psycopg2://", "postgres://"))

    host = parsed.hostname or "localhost"
    port = str(parsed.port or 5432)
    user = parsed.username or "roleskillmap"
    password = parsed.password or "roleskillmap_dev"
    src_db = parsed.path.lstrip("/") or "roleskillmap"
    target_db = f"{src_db}_restore_verify"

    env = os.environ.copy()
    env["PGPASSWORD"] = password

    print(f"[TC33] Source Database: {src_db}@{host}:{port}")
    print(f"[TC33] Ephemeral Target: {target_db}")
    print(f"[TC33] Verifying disaster recovery coverage across {len(CORE_28_TABLES)} core enterprise tables.")

    # 1. Connect to source DB and record row counts
    src_conn = psycopg2.connect(
        dbname=src_db, user=user, password=password, host=host, port=port
    )
    src_counts = {}
    with src_conn.cursor() as cur:
        for tbl in CORE_28_TABLES:
            cur.execute(f'SELECT count(*) FROM "{tbl}";')
            src_counts[tbl] = cur.fetchone()[0]
    src_conn.close()

    # 2. Dump source DB 28 core tables to a temporary file
    with tempfile.NamedTemporaryFile(suffix=".sql", delete=False) as dump_file:
        dump_path = dump_file.name

    try:
        print("[TC33] Creating pg_dump snapshot for 28 core tables...")
        dump_cmd = [
            "pg_dump",
            "-h", host,
            "-p", port,
            "-U", user,
            "--no-owner",
            "--no-privileges",
            "-F", "p",
            "-f", dump_path,
        ]
        for tbl in CORE_28_TABLES:
            dump_cmd.extend(["-t", tbl])
        dump_cmd.append(src_db)

        res = subprocess.run(dump_cmd, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[FAIL] pg_dump failed: {res.stderr}", file=sys.stderr)
            return 1

        print(f"[TC33] Dump created successfully ({os.path.getsize(dump_path)} bytes).")

        # 3. Create ephemeral database
        print(f"[TC33] Creating ephemeral database: {target_db}...")
        subprocess.run(
            ["dropdb", "-h", host, "-p", port, "-U", user, "--if-exists", target_db],
            env=env,
            capture_output=True,
        )
        res = subprocess.run(
            ["createdb", "-h", host, "-p", port, "-U", user, target_db],
            env=env,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print(f"[FAIL] createdb failed: {res.stderr}", file=sys.stderr)
            return 1

        # 4. Restore dump to ephemeral database
        print("[TC33] Restoring dump to ephemeral database via psql...")
        with open(dump_path, "r") as f_in:
            res = subprocess.run(
                ["psql", "-h", host, "-p", port, "-U", user, "-d", target_db, "-q"],
                env=env,
                stdin=f_in,
                capture_output=True,
                text=True,
            )
        if res.returncode != 0:
            print(f"[FAIL] psql restore failed: {res.stderr}", file=sys.stderr)
            return 1

        # 5. Connect to ephemeral DB and verify row counts match 100%
        print("[TC33] Verifying 100% table and row count fidelity...")
        target_conn = psycopg2.connect(
            dbname=target_db, user=user, password=password, host=host, port=port
        )
        mismatches = []
        with target_conn.cursor() as cur:
            for tbl, expected_count in src_counts.items():
                try:
                    cur.execute(f'SELECT count(*) FROM "{tbl}";')
                    actual_count = cur.fetchone()[0]
                    if actual_count != expected_count:
                        mismatches.append(
                            f"Table '{tbl}': expected {expected_count}, got {actual_count}"
                        )
                except Exception as e:
                    mismatches.append(f"Table '{tbl}' query error: {e}")

            # Smoke integrity queries
            cur.execute("SELECT count(*) FROM job_roles;")
            role_count = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM skills;")
            skill_count = cur.fetchone()[0]
            print(f"[TC33] Restored DB verified: {role_count} roles, {skill_count} skills.")

        target_conn.close()

        if mismatches:
            print(f"[FAIL] {len(mismatches)} table count mismatches detected:", file=sys.stderr)
            for m in mismatches:
                print(f"  - {m}", file=sys.stderr)
            return 1

        print(f"[TC33] PASS: 100% fidelity across all {len(CORE_28_TABLES)} tables.")
        return 0

    finally:
        # Cleanup dump file
        if os.path.exists(dump_path):
            os.remove(dump_path)
        # Teardown ephemeral DB
        subprocess.run(
            ["dropdb", "-h", host, "-p", port, "-U", user, "--if-exists", target_db],
            env=env,
            capture_output=True,
        )
        print(f"[TC33] Cleaned up ephemeral database and temporary files.")


if __name__ == "__main__":
    sys.exit(main())
