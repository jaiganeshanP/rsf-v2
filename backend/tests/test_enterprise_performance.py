"""Enterprise Database Index Performance Verification (TC32)."""
from sqlalchemy import text
from app.database import engine


def test_tc32_tenant_scoped_index_performance():
    """TC32: Verify tenant-scoped composite index scan and sub-15ms execution time."""
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM job_roles WHERE id LIKE 'P%-%'"))
        try:
            # Give the planner enough rows to compare composite and single-column
            # selectivity.
            conn.execute(text("""
                INSERT INTO job_roles (id, company_id, department_id, job_title, job_family, career_level, industry)
                SELECT 'P' || n || '-' || d.rn, d.company_id, d.id,
                       'UAT Performance Role ' || (n % 80), 'Engineering', 'Senior', 'Technology'
                FROM generate_series(1, 2400) AS n
                CROSS JOIN (
                    SELECT id, company_id, row_number() OVER (ORDER BY company_id, id) AS rn
                    FROM (
                        SELECT DISTINCT ON (company_id) id, company_id
                        FROM departments
                        WHERE company_id IN ('C001', 'C002', 'C003')
                        ORDER BY company_id, id
                    ) sub
                ) AS d
            """))
            conn.execute(text("ANALYZE job_roles"))
            # Enforce index scan in session planner to verify index validity
            conn.execute(text("SET enable_seqscan = off;"))

            # Explain analyze on tenant-scoped query
            query = text(
                "EXPLAIN (ANALYZE, BUFFERS) "
                "SELECT * FROM job_roles WHERE company_id = 'C001' AND job_title = 'UAT Performance Role 1';"
            )
            result = conn.execute(query).fetchall()
            plan_lines = [r[0] for r in result]
            plan_text = "\n".join(plan_lines)

            print("\nQuery Plan:\n", plan_text)

            # 1. Assert Index Scan is utilized
            assert (
                "Index Scan using ix_job_roles_company_title on job_roles" in plan_text
                or "Bitmap Index Scan on ix_job_roles_company_title" in plan_text
            ), f"Expected index scan using ix_job_roles_company_title, got:\n{plan_text}"

            # 2. Extract and assert execution time is under 15ms
            # PostgreSQL output: "Execution Time: 0.034 ms"
            exec_line = next(line for line in plan_lines if "Execution Time" in line)
            exec_ms = float(exec_line.split(":")[1].replace("ms", "").strip())
            print(f"\nExecution time: {exec_ms} ms (SLA < 15.0 ms)")
            assert exec_ms < 15.0, f"Execution time {exec_ms}ms exceeded 15ms SLA"
        finally:
            conn.execute(text("DELETE FROM job_roles WHERE id LIKE 'P%-%'"))
            conn.commit()
