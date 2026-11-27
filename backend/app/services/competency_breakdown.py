"""Skill-Level Competency Breakdown Service.

Provides granular, level-by-level competency breakdowns (L1 to L5) for every skill:
- Skill-specific learning outcomes
- Concepts and subskills
- Practical exercises
- Expected performance
- Assessment criteria
- Evidence of proficiency
- Estimated learning effort (hours)

Official ABC proficiency descriptors in `proficiency_levels` are preserved untouched;
competency breakdowns are stored separately in `skill_level_competencies`.
"""

from __future__ import annotations

from typing import Any
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Skill, SkillLevelCompetency, ProficiencyLevel, SkillLibraryMetadata
from app.services.curated_competencies import CURATED_SKILL_COMPETENCIES


# ---------------------------------------------------------------------------
# Curated Competency Data for Core Technologies (e.g. Python, SQL, FastAPI, PyTorch)
# ---------------------------------------------------------------------------

CURATED_COMPETENCIES: dict[str, dict[int, dict[str, Any]]] = {
    "python": {
        1: {
            "learning_outcomes": [
                "Understand Python data types, syntax rules, and standard variable scoping.",
                "Implement conditional logic (if-elif-else) and structured loops (for, while).",
                "Define modular functions with arguments and return values.",
                "Perform basic file input/output operations and handle text data.",
            ],
            "concepts_and_subskills": [
                "Integers, Floats, Strings, Booleans",
                "Lists, Tuples, Dictionaries, Sets",
                "Control Flow and Range iteration",
                "Built-in functions (len, print, input, range, zip)",
                "Basic File I/O (open, read, write)",
            ],
            "practical_exercises": [
                {
                    "title": "Interactive CLI Calculator",
                    "description": "Build a command-line arithmetic evaluator with user input validation and loop control.",
                    "task_type": "coding_exercise",
                },
                {
                    "title": "Log File Line Counter",
                    "description": "Read a system log file, count HTTP status codes, and output a formatted summary report.",
                    "task_type": "scripting_task",
                },
            ],
            "expected_performance": "Writes working Python scripts under direct guidance or following established patterns without basic syntax errors.",
            "assessment_criteria": [
                "Code executes without IndentationError or TypeError",
                "Variables follow PEP 8 naming conventions",
                "Functions accept parameters and return expected data structures",
            ],
            "evidence_of_proficiency": "Executable Python script demonstrating control flow and data structure manipulation.",
            "estimated_learning_hours": 15.0,
        },
        2: {
            "learning_outcomes": [
                "Design and instantiate object-oriented classes with encapsulation.",
                "Handle runtime anomalies gracefully using try-except-finally blocks.",
                "Leverage Python list/dict comprehensions and generator expressions.",
                "Structure modular multi-file Python packages with __init__.py.",
            ],
            "concepts_and_subskills": [
                "Class definitions, instance attributes, self parameter",
                "Inheritance, method overriding, and super() calls",
                "Exception hierarchies and custom exception classes",
                "List, dictionary, and set comprehensions",
                "Standard library modules: os, sys, json, math, datetime",
            ],
            "practical_exercises": [
                {
                    "title": "OOP Warehouse Inventory Manager",
                    "description": "Implement an Item and Inventory class with JSON export, stock alerts, and custom OutOfStockException.",
                    "task_type": "oop_project",
                },
                {
                    "title": "Data Transformation Pipeline",
                    "description": "Transform messy CSV records into validated domain objects with structured error logging.",
                    "task_type": "data_pipeline",
                },
            ],
            "expected_performance": "Writes modular object-oriented Python code autonomously with standard error handling and PEP 8 conformity.",
            "assessment_criteria": [
                "Correct class hierarchy and encapsulation",
                "Robust exception handling with specific exception types",
                "Idiomatic comprehension usage without nested complexity",
            ],
            "evidence_of_proficiency": "Multi-module repository with unit tests testing class behavior and error conditions.",
            "estimated_learning_hours": 25.0,
        },
        3: {
            "learning_outcomes": [
                "Implement custom function and method decorators with @functools.wraps.",
                "Write lazy generators and memory-efficient iterators using yield.",
                "Apply static type annotations with typing (Union, Optional, Callable, Generics).",
                "Construct asynchronous concurrency pipelines using asyncio and async/await.",
                "Author custom context managers supporting clean resource teardown.",
            ],
            "concepts_and_subskills": [
                "Closures and higher-order functions",
                "Decorators with arguments and class decorators",
                "Generators, yield from, and itertools",
                "Context Manager protocol (__enter__, __exit__ and @contextmanager)",
                "Asyncio event loop, Coroutines, Tasks, and Gather",
                "Type hints, Protocol, and mypy validation",
            ],
            "practical_exercises": [
                {
                    "title": "Distributed Rate-Limiting Decorator",
                    "description": "Build a reusable @rate_limit decorator using asyncio and sliding-window token bucket algorithm.",
                    "task_type": "advanced_decorator",
                },
                {
                    "title": "High-Throughput Async HTTP Fetcher",
                    "description": "Build a concurrent API scraper with asyncio.Semaphore, retry backoff, and streaming JSON parsing.",
                    "task_type": "async_system",
                },
            ],
            "expected_performance": "Architects idiomatic, typed, high-performance Python services. Operates comfortably with asynchronous I/O and custom metaprogramming constructs.",
            "assessment_criteria": [
                "Decorator preserves function signature and docstrings",
                "Generators stream large datasets with minimal memory footprint (<50MB)",
                "Asyncio event loop free of blocking I/O calls",
                "100% type coverage passing mypy --strict",
            ],
            "evidence_of_proficiency": "Production-grade asynchronous service module with custom decorators and 90%+ pytest coverage.",
            "estimated_learning_hours": 35.0,
        },
        4: {
            "learning_outcomes": [
                "Design enterprise framework primitives using metaclasses and descriptor protocol.",
                "Analyze and eliminate CPU and memory bottlenecks using cProfile and tracemalloc.",
                "Manage CPython internals: GIL behavior, refcounting, and garbage collection cycles.",
                "Architect scalable microservice packages with automated CI/CD and semantic versioning.",
            ],
            "concepts_and_subskills": [
                "Metaclasses: __new__, __init_subclass__, and type construction",
                "Descriptor protocol: __get__, __set__, __delete__",
                "CPython internals: bytecode disassembly (dis), GIL contention",
                "Memory profiling: tracemalloc, objgraph, memory_profiler",
                "C-extensions / Cython / PyO3 FFI integration basics",
            ],
            "practical_exercises": [
                {
                    "title": "Custom Declarative ORM & Validation Engine",
                    "description": "Build a lightweight declarative model engine using descriptors and __init_subclass__ similar to Pydantic/SQLAlchemy.",
                    "task_type": "framework_engine",
                },
                {
                    "title": "High-Volume Profiling & Memory Leak Audit",
                    "description": "Profile an allocation-heavy service, identify cyclic garbage collector leaks, and optimize throughput by 3x.",
                    "task_type": "profiling_audit",
                },
            ],
            "expected_performance": "Architects reusable enterprise libraries and high-throughput Python backends. Diagnoses low-level runtime behavior and mentors senior engineers.",
            "assessment_criteria": [
                "Flawless descriptor protocol implementation without memory leaks",
                "Measurable benchmark proving >2x performance improvement",
                "Zero unwanted circular references in garbage collector",
            ],
            "evidence_of_proficiency": "Published open-source library or internal enterprise framework package with benchmarking suite.",
            "estimated_learning_hours": 45.0,
        },
        5: {
            "learning_outcomes": [
                "Set organizational Python engineering standards, tooling, and governance.",
                "Optimize Python runtime and interpreter performance for multi-tenant enterprise platforms.",
                "Author Python Enhancement Proposals (PEPs) or architect mission-critical distributed engines.",
            ],
            "concepts_and_subskills": [
                "AST manipulation and custom compiler transforms",
                "Distributed Python execution at enterprise scale",
                "Subinterpreters (PEP 684) and free-threaded CPython (PEP 703)",
                "Architectural governance and cross-department leadership",
            ],
            "practical_exercises": [
                {
                    "title": "Enterprise Static Analysis Linter (AST-Based)",
                    "description": "Build a custom AST visitor enforcing internal architectural constraints and security compliance across repos.",
                    "task_type": "compiler_tool",
                },
            ],
            "expected_performance": "Company-wide technical authority. Drives multi-year technology roadmaps, evaluates language versions, and establishes architectural standards.",
            "assessment_criteria": [
                "Industry-level architectural impact and technical vision",
                "Design of fault-tolerant distributed platforms serving millions of requests",
            ],
            "evidence_of_proficiency": "Architectural Design Records (ADRs), conference presentations, or significant contributions to Python ecosystem.",
            "estimated_learning_hours": 60.0,
        },
    },
    "sql": {
        1: {
            "learning_outcomes": [
                "Query tabular databases with basic SELECT, FROM, and WHERE clauses.",
                "Filter and sort query results with ORDER BY, LIMIT, and comparison operators.",
            ],
            "concepts_and_subskills": ["SELECT", "WHERE", "ORDER BY", "LIMIT", "AND/OR/NOT", "IN/BETWEEN"],
            "practical_exercises": [
                {"title": "Customer Data Query", "description": "Extract active customers created in the last 30 days.", "task_type": "sql_query"}
            ],
            "expected_performance": "Writes simple SELECT queries under supervision.",
            "assessment_criteria": ["Query syntax is valid", "Correct filtering conditions"],
            "evidence_of_proficiency": "Tested SQL queries against sample relational database.",
            "estimated_learning_hours": 12.0,
        },
        2: {
            "learning_outcomes": [
                "Aggregate data with GROUP BY, HAVING, and aggregate functions.",
                "Join multiple tables using INNER JOIN, LEFT JOIN, and RIGHT JOIN.",
            ],
            "concepts_and_subskills": ["GROUP BY", "HAVING", "COUNT/SUM/AVG/MIN/MAX", "INNER/LEFT JOIN", "Aliases"],
            "practical_exercises": [
                {"title": "Monthly Revenue by Department", "description": "Aggregate order revenue by department across multiple joined tables.", "task_type": "sql_query"}
            ],
            "expected_performance": "Autonomously writes multi-table join and grouping queries.",
            "assessment_criteria": ["Correct join keys and no unintended Cartesian products", "Proper HAVING clause usage"],
            "evidence_of_proficiency": "Analytical report generated via SQL script.",
            "estimated_learning_hours": 20.0,
        },
        3: {
            "learning_outcomes": [
                "Construct complex analytics with Window Functions (ROW_NUMBER, RANK, LAG, LEAD, PARTITION BY).",
                "Structure reusable queries using Common Table Expressions (WITH CTEs) and Subqueries.",
                "Design transactional integrity with BEGIN, COMMIT, ROLLBACK and isolation levels.",
            ],
            "concepts_and_subskills": ["OVER (PARTITION BY ... ORDER BY)", "CTEs (WITH)", "LAG/LEAD", "Transactions & ACID", "Subqueries"],
            "practical_exercises": [
                {"title": "Quarterly Customer Cohort Retention", "description": "Calculate retention rates over time using window functions and CTEs.", "task_type": "advanced_sql"}
            ],
            "expected_performance": "Designs complex analytical queries and robust transactional updates without supervision.",
            "assessment_criteria": ["Correct window frame definitions", "Zero data anomalies under concurrent transactions"],
            "evidence_of_proficiency": "Complex financial reporting script with verified mathematical accuracy.",
            "estimated_learning_hours": 30.0,
        },
        4: {
            "learning_outcomes": [
                "Analyze query execution plans using EXPLAIN ANALYZE.",
                "Optimize table indexing strategies (B-Tree, GIN, Partial, Composite indexes).",
                "Design database partitioning and high-concurrency lock strategies.",
            ],
            "concepts_and_subskills": ["EXPLAIN ANALYZE", "Index tuning", "Table partitioning", "Lock contention (Row/Table locks)"],
            "practical_exercises": [
                {"title": "Slow Query Optimization Sprint", "description": "Optimize a 12-second execution plan down to <50ms using indexing and query restructuring.", "task_type": "perf_tuning"}
            ],
            "expected_performance": "Diagnoses database bottlenecks, designs schema migrations, and optimizes mission-critical query latency.",
            "assessment_criteria": ["Measurable >10x reduction in query execution time", "Optimal index scan vs sequential scan"],
            "evidence_of_proficiency": "Performance tuning report with before/after query execution plans.",
            "estimated_learning_hours": 40.0,
        },
        5: {
            "learning_outcomes": [
                "Architect enterprise database high-availability, replication topologies, and sharding.",
                "Govern organization-wide data modeling, schema migration strategies, and disaster recovery.",
            ],
            "concepts_and_subskills": ["Replication (Streaming/Logical)", "Distributed DB Architecture", "Sharding & Connection Pooling", "Data Governance"],
            "practical_exercises": [
                {"title": "Multi-Region High Availability Plan", "description": "Design an active-passive cross-region failover and schema migration topology.", "task_type": "db_architecture"}
            ],
            "expected_performance": "Principal database architect setting company-wide persistence standards.",
            "assessment_criteria": ["High-availability RTO/RPO targets met", "Zero downtime migration architecture"],
            "evidence_of_proficiency": "Enterprise Database Architecture Strategy Document.",
            "estimated_learning_hours": 50.0,
        },
    },
}


def _generate_fallback_competencies(skill_name: str, category: str, definition: str, level: int) -> dict[str, Any]:
    """Dynamically generate robust, level-appropriate competencies for any skill not in curated map."""
    level_titles = {
        1: ("Foundation", "Basic Conceptual Knowledge", 12.0),
        2: ("Intermediate", "Autonomous Operational Application", 20.0),
        3: ("Competent", "Advanced Problem Solving & Integration", 30.0),
        4: ("Advanced", "System Architecture & Performance Tuning", 40.0),
        5: ("Expert", "Enterprise Governance & Strategic Mastery", 50.0),
    }
    lvl_name, standard, hours = level_titles.get(level, ("Competent", "Standard Competency", 25.0))

    outcomes = [
        f"Demonstrate {lvl_name} understanding of {skill_name} within {category}.",
        f"Execute {standard.lower()} tasks aligned with {skill_name} requirements.",
    ]
    if level >= 3:
        outcomes.append(f"Troubleshoot, optimize, and integrate {skill_name} in complex operational workflows.")
    if level >= 4:
        outcomes.append(f"Architect solutions, establish team standards, and review complex implementations in {skill_name}.")

    concepts = [
        f"Core principles of {skill_name}",
        f"{category} standard conventions and syntax",
        f"Tooling and operational workflows for {skill_name}",
    ]
    if level >= 3:
        concepts.extend([f"Advanced configuration and tuning in {skill_name}", f"Error analysis and edge-case handling"])
    if level >= 4:
        concepts.extend([f"Architectural design patterns", f"Enterprise performance and scalability"])

    exercises = [
        {
            "title": f"{skill_name} Level {level} Practical Assessment",
            "description": f"Hands-on exercise demonstrating {lvl_name} competence in {skill_name}.",
            "task_type": "practical_project",
        }
    ]

    expected = f"Demonstrates {standard} in {skill_name}. Operates at benchmark Level {level}."
    criteria = [
        f"Meets all {lvl_name} benchmarks defined for {skill_name}",
        f"Produces valid, verifiable work evidence",
    ]
    evidence = f"Verified work artifact or evaluation demonstrating Level {level} execution in {skill_name}."

    return {
        "learning_outcomes": outcomes,
        "concepts_and_subskills": concepts,
        "practical_exercises": exercises,
        "expected_performance": expected,
        "assessment_criteria": criteria,
        "evidence_of_proficiency": evidence,
        "estimated_learning_hours": hours,
    }


def seed_skill_level_competencies(db: Session) -> int:
    """Seed or update skill level competencies for all skills in database."""
    skills = db.execute(select(Skill)).scalars().all()
    count = 0

    existing_comps = {
        (c.skill_id, c.level): c
        for c in db.execute(select(SkillLevelCompetency)).scalars().all()
    }

    for s in skills:
        key = s.name.strip().lower()
        # 1. Direct ID lookup in comprehensive CURATED_SKILL_COMPETENCIES (S001-S065)
        curated_skill_entry = CURATED_SKILL_COMPETENCIES.get(s.id)
        if not curated_skill_entry:
            # Lookup by matching skill name
            for cid, cdata in CURATED_SKILL_COMPETENCIES.items():
                c_name = cdata.get("name", "").strip().lower()
                if c_name == key or key == c_name:
                    curated_skill_entry = cdata
                    break

        curated_levels = curated_skill_entry.get("levels") if curated_skill_entry else None

        # 2. Legacy key search if ID lookup fails
        if not curated_levels:
            for c_key in CURATED_COMPETENCIES:
                if c_key in key:
                    curated_levels = CURATED_COMPETENCIES[c_key]
                    break

        for lvl in range(1, 6):
            existing = existing_comps.get((s.id, lvl))

            if curated_levels and lvl in curated_levels:
                c_data = curated_levels[lvl]
            else:
                c_data = _generate_fallback_competencies(s.name, s.category, s.definition or "", lvl)

            if existing is None:
                new_comp = SkillLevelCompetency(
                    skill_id=s.id,
                    level=lvl,
                    learning_outcomes=c_data["learning_outcomes"],
                    concepts_and_subskills=c_data["concepts_and_subskills"],
                    practical_exercises=c_data["practical_exercises"],
                    expected_performance=c_data["expected_performance"],
                    assessment_criteria=c_data["assessment_criteria"],
                    evidence_of_proficiency=c_data["evidence_of_proficiency"],
                    estimated_learning_hours=c_data["estimated_learning_hours"],
                )
                db.add(new_comp)
                count += 1
            else:
                # Update existing if needed
                existing.learning_outcomes = c_data["learning_outcomes"]
                existing.concepts_and_subskills = c_data["concepts_and_subskills"]
                existing.practical_exercises = c_data["practical_exercises"]
                existing.expected_performance = c_data["expected_performance"]
                existing.assessment_criteria = c_data["assessment_criteria"]
                existing.evidence_of_proficiency = c_data["evidence_of_proficiency"]
                existing.estimated_learning_hours = c_data["estimated_learning_hours"]

    db.commit()
    return count


def get_skill_competencies(db: Session, skill_id: str) -> list[dict[str, Any]]:
    """Retrieve all L1-L5 competency breakdowns for a skill, seeding if missing."""
    comps = db.execute(
        select(SkillLevelCompetency)
        .where(SkillLevelCompetency.skill_id == skill_id)
        .order_by(SkillLevelCompetency.level.asc())
    ).scalars().all()

    if not comps:
        seed_skill_level_competencies(db)
        comps = db.execute(
            select(SkillLevelCompetency)
            .where(SkillLevelCompetency.skill_id == skill_id)
            .order_by(SkillLevelCompetency.level.asc())
        ).scalars().all()

    skill = db.get(Skill, skill_id)
    skill_name = skill.name if skill else skill_id
    library = db.get(SkillLibraryMetadata, skill_id)
    details = library.details if library and library.company_id else {}

    result = []
    for c in comps:
        result.append({
            "id": c.id,
            "skill_id": c.skill_id,
            "skill_name": skill_name,
            "level": c.level,
            "learning_outcomes": c.learning_outcomes,
            "concepts_and_subskills": c.concepts_and_subskills,
            "practical_exercises": c.practical_exercises,
            **_approved_performance(c, details),
            "evidence_of_proficiency": c.evidence_of_proficiency,
            "estimated_learning_hours": float(c.estimated_learning_hours),
        })
    return result


def get_skill_level_competency(db: Session, skill_id: str, level: int) -> dict[str, Any] | None:
    """Retrieve competency breakdown for a specific skill and level."""
    comp = db.execute(
        select(SkillLevelCompetency).where(
            SkillLevelCompetency.skill_id == skill_id,
            SkillLevelCompetency.level == level,
        )
    ).scalar_one_or_none()

    if comp is None:
        seed_skill_level_competencies(db)
        comp = db.execute(
            select(SkillLevelCompetency).where(
                SkillLevelCompetency.skill_id == skill_id,
                SkillLevelCompetency.level == level,
            )
        ).scalar_one_or_none()

    if comp is None:
        return None

    skill = db.get(Skill, skill_id)
    library = db.get(SkillLibraryMetadata, skill_id)
    return {
        "id": comp.id,
        "skill_id": comp.skill_id,
        "skill_name": skill.name if skill else skill_id,
        "level": comp.level,
        "learning_outcomes": comp.learning_outcomes,
        "concepts_and_subskills": comp.concepts_and_subskills,
        "practical_exercises": comp.practical_exercises,
        **_approved_performance(comp, library.details if library and library.company_id else {}),
        "evidence_of_proficiency": comp.evidence_of_proficiency,
        "estimated_learning_hours": float(comp.estimated_learning_hours),
    }


def _approved_performance(competency, details):
    criteria = details.get("assessment_criteria") or ""
    return {
        "expected_performance": (details.get("proficiency_levels") or {}).get(
            f"L{competency.level}", competency.expected_performance,
        ),
        "assessment_criteria": [item.strip() for item in criteria.split(";") if item.strip()] or competency.assessment_criteria,
    }

