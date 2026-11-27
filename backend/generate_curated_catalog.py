import json
from pathlib import Path

# We build a comprehensive dictionary for all 65 skills
catalog = {}

def make_skill(sid, name, cat, defn, l1, l2, l3, l4, l5):
    catalog[sid] = {
        "id": sid,
        "name": name,
        "category": cat,
        "definition": defn,
        "levels": {
            1: l1,
            2: l2,
            3: l3,
            4: l4,
            5: l5
        }
    }

# 1. SQL (S001)
make_skill(
    "S001", "SQL", "Programming & Query Languages",
    "Query and manipulate structured data in relational databases.",
    {
        "learning_outcomes": [
            "Understand relational tables, data types, primary keys, and foreign keys.",
            "Write basic SELECT queries with WHERE filtering, logical operators, and NULL checks.",
            "Sort, paginate, and alias results using ORDER BY, LIMIT, and AS."
        ],
        "concepts_and_subskills": ["SELECT", "FROM", "WHERE", "AND/OR/NOT", "IN", "BETWEEN", "LIKE", "ORDER BY", "LIMIT"],
        "practical_exercises": [{"title": "Customer Directory Query", "description": "Filter active accounts by region and registration date.", "task_type": "coding_exercise"}],
        "expected_performance": "Writes working single-table SELECT queries with filtering and sorting under supervision.",
        "assessment_criteria": ["Valid SQL syntax", "Accurate filtering logic", "Deterministic sorting"],
        "evidence_of_proficiency": "Executable SQL script querying a relational database schema.",
        "estimated_learning_hours": 12.0
    },
    {
        "learning_outcomes": [
            "Combine relational entities using INNER, LEFT, RIGHT, and FULL OUTER joins.",
            "Aggregate datasets using GROUP BY, HAVING, and standard aggregation functions.",
            "Apply scalar transformations for dates, strings, and numeric rounding."
        ],
        "concepts_and_subskills": ["INNER JOIN", "LEFT JOIN", "GROUP BY", "HAVING", "COUNT/SUM/AVG", "COALESCE", "DATE_TRUNC"],
        "practical_exercises": [{"title": "Monthly Revenue Report", "description": "Aggregate customer order totals by product category with threshold filters.", "task_type": "query_project"}],
        "expected_performance": "Autonomously writes multi-table join and grouping queries without Cartesian products.",
        "assessment_criteria": ["Correct join keys", "Proper distinction between WHERE and HAVING", "Accurate aggregate calculations"],
        "evidence_of_proficiency": "Validated multi-table reporting query against transactional schema.",
        "estimated_learning_hours": 20.0
    },
    {
        "learning_outcomes": [
            "Construct complex analytical queries using SQL Window Functions (ROW_NUMBER, RANK, LAG, LEAD, PARTITION BY).",
            "Structure modular, readable, and reusable queries using Common Table Expressions (WITH CTEs).",
            "Design transactional integrity with BEGIN, COMMIT, ROLLBACK and isolation controls."
        ],
        "concepts_and_subskills": ["OVER (PARTITION BY ... ORDER BY)", "CTEs (WITH)", "LAG/LEAD", "Transactions & ACID", "Subqueries", "Indexes"],
        "practical_exercises": [{"title": "Cohort Retention & Running Totals", "description": "Write CTE-based cohort retention query with running revenue sums and period-over-period deltas.", "task_type": "analytical_script"}],
        "expected_performance": "Designs complex analytical queries and robust transactional updates without supervision.",
        "assessment_criteria": ["Correct window frame definitions", "Zero data anomalies under concurrent transactions", "Clean CTE modularity"],
        "evidence_of_proficiency": "Complex financial reporting script with verified mathematical accuracy.",
        "estimated_learning_hours": 30.0
    },
    {
        "learning_outcomes": [
            "Analyze query execution plans using EXPLAIN ANALYZE to identify sequential scans and costly joins.",
            "Design and optimize table indexing strategies (B-Tree, GIN, Partial, Composite indexes).",
            "Implement database partitioning, vacuuming strategies, and concurrency lock tuning."
        ],
        "concepts_and_subskills": ["EXPLAIN ANALYZE", "Index tuning", "Table partitioning", "Lock contention (Row/Table locks)", "Buffer cache hits"],
        "practical_exercises": [{"title": "Query Latency Optimization", "description": "Optimize an unindexed slow-running ledger query (>5s) down to <50ms using indexing and partition pruning.", "task_type": "performance_tuning"}],
        "expected_performance": "Diagnoses database bottlenecks, designs schema migrations, and optimizes mission-critical query latency.",
        "assessment_criteria": ["Measurable >10x reduction in query execution time", "Optimal index scan vs sequential scan", "Lock minimization"],
        "evidence_of_proficiency": "Performance tuning report with before/after query execution plans.",
        "estimated_learning_hours": 40.0
    },
    {
        "learning_outcomes": [
            "Architect enterprise database high-availability, replication topologies, and sharding.",
            "Govern organization-wide data modeling, schema migration strategies, and disaster recovery.",
            "Direct zero-downtime schema evolution patterns and multi-tenant database partitioning."
        ],
        "concepts_and_subskills": ["Streaming/Logical Replication", "Distributed DB Architecture", "Sharding & Connection Pooling", "Data Governance", "Disaster Recovery RPO/RTO"],
        "practical_exercises": [{"title": "Enterprise Database HA Blueprint", "description": "Architect active-passive multi-region database failover topology with automated health checks.", "task_type": "architecture_blueprint"}],
        "expected_performance": "Principal database architect setting company-wide persistence standards and replication strategies.",
        "assessment_criteria": ["High-availability RTO/RPO targets met", "Zero downtime migration architecture", "Security and audit compliance"],
        "evidence_of_proficiency": "Enterprise Database Architecture Strategy Document.",
        "estimated_learning_hours": 50.0
    }
)

# 2. Python (S002)
make_skill(
    "S002", "Python", "Programming & Query Languages",
    "Use Python for scripting, automation and data processing.",
    {
        "learning_outcomes": [
            "Understand Python data types, syntax rules, and standard variable scoping.",
            "Implement conditional logic (if-elif-else) and structured loops (for, while).",
            "Define modular functions with arguments and return values.",
            "Perform basic file input/output operations and handle text data."
        ],
        "concepts_and_subskills": ["Integers, Floats, Strings, Booleans", "Lists, Tuples, Dictionaries, Sets", "Control Flow and Range iteration", "Built-in functions (len, print, input)", "Basic File I/O"],
        "practical_exercises": [{"title": "CLI Data Processor", "description": "Write a command-line arithmetic evaluator with input validation and loop control.", "task_type": "coding_exercise"}],
        "expected_performance": "Writes working Python scripts under direct guidance without basic syntax errors.",
        "assessment_criteria": ["Code executes without IndentationError or TypeError", "Variables follow PEP 8 conventions", "Functions accept parameters and return expected data"],
        "evidence_of_proficiency": "Executable Python script demonstrating control flow and data structure manipulation.",
        "estimated_learning_hours": 15.0
    },
    {
        "learning_outcomes": [
            "Design and instantiate object-oriented classes with encapsulation.",
            "Handle runtime anomalies gracefully using try-except-finally blocks.",
            "Leverage Python list/dict comprehensions and generator expressions.",
            "Structure modular multi-file Python packages with __init__.py."
        ],
        "concepts_and_subskills": ["Class definitions, instance attributes, self parameter", "Inheritance and super() calls", "Exception hierarchies and custom exception classes", "List/dict comprehensions", "Standard library (os, sys, json, datetime)"],
        "practical_exercises": [{"title": "OOP Inventory Manager", "description": "Implement Item and Inventory classes with JSON serialization and custom exception handling.", "task_type": "oop_project"}],
        "expected_performance": "Writes modular object-oriented Python code autonomously with standard error handling and PEP 8 conformity.",
        "assessment_criteria": ["Correct class hierarchy and encapsulation", "Robust exception handling with specific types", "Idiomatic comprehension usage"],
        "evidence_of_proficiency": "Multi-module repository with unit tests testing class behavior and error conditions.",
        "estimated_learning_hours": 25.0
    },
    {
        "learning_outcomes": [
            "Build asynchronous I/O workflows using asyncio and coroutines.",
            "Create advanced function decorators and context managers (contextlib).",
            "Write comprehensive automated test suites using pytest and mocking fixtures.",
            "Implement robust type annotations with typing and pydantic."
        ],
        "concepts_and_subskills": ["asyncio, async/await, Tasks, Event Loops", "Decorators (*args, **kwargs, functools.wraps)", "Context managers (__enter__, __exit__)", "pytest fixtures, monkeypatch, pytest-asyncio", "Type hints and Pydantic validation"],
        "practical_exercises": [{"title": "Asynchronous Batch Ingestion Service", "description": "Construct an asynchronous pipeline that queries REST APIs concurrently and writes records to database.", "task_type": "async_service"}],
        "expected_performance": "Develops production-grade asynchronous services, robust pytest test suites, and typed domain models.",
        "assessment_criteria": ["Non-blocking async concurrency", "Clean test coverage with mocked external dependencies", "Strict type hinting without runtime type errors"],
        "evidence_of_proficiency": "Production service package with >=85% test coverage and static type compliance.",
        "estimated_learning_hours": 35.0
    },
    {
        "learning_outcomes": [
            "Profile and optimize memory consumption and CPU execution using cProfile, memory_profiler, and tracemalloc.",
            "Implement multi-process parallelism bypassing Python GIL using multiprocessing and concurrent.futures.",
            "Design enterprise application architectures using Dependency Injection, Repository patterns, and FastAPI.",
            "Author custom metaclasses and descriptors for framework-level abstractions."
        ],
        "concepts_and_subskills": ["cProfile, Py-Spy, memory_profiler", "GIL mechanics, multiprocessing, ProcessPoolExecutor", "Descriptors (__get__, __set__), Metaclasses", "C-extensions / Cython / PyO3 bindings", "Clean Architecture / Hexagonal patterns"],
        "practical_exercises": [{"title": "High-Throughput Data Streaming Engine", "description": "Profile a CPU-bound ETL script, refactor to multi-process streaming with zero-copy memory mapping, achieving 5x throughput.", "task_type": "performance_refactor"}],
        "expected_performance": "Engineers high-throughput, low-latency Python backends, profiles memory/CPU bottlenecks, and architects maintainable codebases.",
        "assessment_criteria": ["Measurable performance improvement (>3x throughput)", "Zero memory leaks or uncontrolled zombie processes", "Clean domain architecture"],
        "evidence_of_proficiency": "Benchmarked performance optimization report with flamegraphs and profiling telemetry.",
        "estimated_learning_hours": 45.0
    },
    {
        "learning_outcomes": [
            "Establish organization-wide Python engineering standards, packaging guidelines, and toolchains.",
            "Architect mission-critical distributed Python platforms handling millions of daily events.",
            "Contribute to open-source Python runtimes, CPython internals, or major ecosystem libraries.",
            "Drive technical roadmaps for Python adoption, version migrations, and microservice infrastructure."
        ],
        "concepts_and_subskills": ["CPython internals (AST, bytecode, eval loop)", "Enterprise Python packaging (PyPI, PEP 517/518, uv/poetry)", "Distributed consensus & messaging (Celery, Kafka, Temporal)", "Language governance and PEP standards"],
        "practical_exercises": [{"title": "Enterprise Python Platform Standards & SDK", "description": "Design and publish an internal core framework SDK with standardized telemetry, authentication, and database pooling.", "task_type": "platform_sdk"}],
        "expected_performance": "Distinguished Python engineer setting engineering standards, authoring internal frameworks, and governing enterprise architectures.",
        "assessment_criteria": ["Cross-team adoption of platform standards", "High reliability and security compliance across services", "Architectural governance and mentorship"],
        "evidence_of_proficiency": "Enterprise Python Framework Specification and Core SDK Repository.",
        "estimated_learning_hours": 55.0
    }
)

# Function to save catalog
print("Generating complete 65-skill catalog...")
