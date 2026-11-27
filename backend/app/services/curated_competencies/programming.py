"""Curated competency definitions for Programming & Query Languages (S001, S002, S013, S014, S015, S045, S046, S053)."""

from typing import Any

PROGRAMMING_SKILLS: dict[str, dict[str, Any]] = {
    "S001": {
        "id": "S001",
        "name": "SQL",
        "category": "Programming & Query Languages",
        "definition": "Query and manipulate structured data in relational databases.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand relational tables, data types, primary keys, and foreign keys.",
                    "Write basic SELECT queries with WHERE filtering, logical operators, and NULL checks.",
                    "Sort, paginate, and alias query outputs using ORDER BY, LIMIT, and AS.",
                ],
                "concepts_and_subskills": [
                    "SELECT, FROM, WHERE clauses",
                    "Comparison operators (=, !=, <, >, <=, >=)",
                    "Logical operators (AND, OR, NOT)",
                    "IN, BETWEEN, IS NULL, LIKE/ILIKE",
                    "ORDER BY (ASC, DESC), LIMIT, OFFSET",
                ],
                "practical_exercises": [
                    {
                        "title": "Customer Directory Query",
                        "description": "Filter active accounts by country and registration date with deterministic ordering and pagination.",
                        "task_type": "coding_exercise",
                    }
                ],
                "expected_performance": "Writes valid single-table SELECT queries with filtering, sorting, and pagination under minimal supervision.",
                "assessment_criteria": [
                    "Query syntax adheres to ANSI SQL standards",
                    "Accurate filtering logic with zero unintended rows",
                    "Deterministic sort orders and aliases",
                ],
                "evidence_of_proficiency": "Executable SQL script querying a relational database schema.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Combine relational entities using INNER, LEFT, RIGHT, and FULL OUTER joins.",
                    "Aggregate multi-row datasets using GROUP BY, HAVING, and standard aggregation functions.",
                    "Apply scalar transformations for dates, strings, and numeric rounding.",
                ],
                "concepts_and_subskills": [
                    "INNER JOIN, LEFT OUTER JOIN, RIGHT OUTER JOIN, FULL OUTER JOIN",
                    "GROUP BY and HAVING filtering",
                    "Aggregate functions (COUNT, SUM, AVG, MIN, MAX)",
                    "Scalar functions (COALESCE, UPPER, LOWER, DATE_TRUNC, EXTRACT)",
                    "Basic subqueries in WHERE and FROM clauses",
                ],
                "practical_exercises": [
                    {
                        "title": "Monthly Revenue Report",
                        "description": "Aggregate customer order totals by product category with threshold filters and currency rounding.",
                        "task_type": "query_project",
                    }
                ],
                "expected_performance": "Autonomously writes multi-table join and grouping queries without Cartesian products.",
                "assessment_criteria": [
                    "Correct join keys and join types",
                    "Proper distinction between WHERE and HAVING filters",
                    "Accurate aggregate calculations and NULL handling",
                ],
                "evidence_of_proficiency": "Validated multi-table reporting query against transactional schema.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Construct complex analytical queries using SQL Window Functions (ROW_NUMBER, RANK, LAG, LEAD, PARTITION BY).",
                    "Structure modular, readable, and reusable queries using Common Table Expressions (WITH CTEs).",
                    "Design transactional integrity with BEGIN, COMMIT, ROLLBACK and isolation controls.",
                ],
                "concepts_and_subskills": [
                    "OVER clause with PARTITION BY and ORDER BY",
                    "Window functions (ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD, NTILE)",
                    "Common Table Expressions (WITH clause, recursive CTEs)",
                    "Transactions & ACID properties",
                    "Subqueries (Correlated subqueries, EXISTS, NOT EXISTS)",
                ],
                "practical_exercises": [
                    {
                        "title": "Cohort Retention & Running Totals",
                        "description": "Write CTE-based cohort retention query calculating running monthly revenue and period-over-period deltas.",
                        "task_type": "analytical_script",
                    }
                ],
                "expected_performance": "Designs complex analytical queries and robust transactional updates without supervision.",
                "assessment_criteria": [
                    "Correct window frame definitions and partitioning semantics",
                    "Zero data anomalies under concurrent transactions",
                    "Clean CTE modularity and maintainability",
                ],
                "evidence_of_proficiency": "Complex financial reporting script with verified mathematical accuracy.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Analyze query execution plans using EXPLAIN ANALYZE to identify sequential scans and costly joins.",
                    "Design and optimize table indexing strategies (B-Tree, GIN, Partial, Composite indexes).",
                    "Implement database partitioning, vacuuming strategies, and concurrency lock tuning.",
                ],
                "concepts_and_subskills": [
                    "EXPLAIN ANALYZE cost, actual time, loops, rows, memory",
                    "B-Tree, GIN, Composite, and Partial indexes",
                    "Join algorithms (Hash Join, Merge Join, Nested Loop)",
                    "Table partitioning (Range, List, Hash) and partition pruning",
                    "Lock contention (Row/Table locks, Deadlock detection)",
                ],
                "practical_exercises": [
                    {
                        "title": "Query Latency Optimization",
                        "description": "Optimize an unindexed slow-running ledger query (>5s) down to <50ms using indexing and partition pruning.",
                        "task_type": "performance_tuning",
                    }
                ],
                "expected_performance": "Diagnoses database bottlenecks, designs schema migrations, and optimizes mission-critical query latency.",
                "assessment_criteria": [
                    "Measurable >10x reduction in query execution time",
                    "Optimal index scan vs sequential scan",
                    "Minimal lock hold times and zero deadlocks",
                ],
                "evidence_of_proficiency": "Performance tuning report with before/after query execution plans.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise database high-availability, replication topologies, and sharding.",
                    "Govern organization-wide data modeling, schema migration strategies, and disaster recovery.",
                    "Direct zero-downtime schema evolution patterns and multi-tenant database partitioning.",
                ],
                "concepts_and_subskills": [
                    "Streaming and logical replication, failover automation",
                    "Zero-downtime schema migrations (expand-contract pattern)",
                    "Distributed database architectures and connection pooling",
                    "Enterprise data governance, compliance auditing, encryption at rest",
                    "Disaster recovery RPO/RTO compliance",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Database HA Blueprint",
                        "description": "Architect active-passive multi-region database failover topology with automated health checks.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal database architect setting company-wide persistence standards and replication strategies.",
                "assessment_criteria": [
                    "High-availability RTO/RPO targets met",
                    "Zero downtime migration architecture",
                    "Security, encryption, and audit compliance",
                ],
                "evidence_of_proficiency": "Enterprise Database Architecture Strategy Document.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S002": {
        "id": "S002",
        "name": "Python",
        "category": "Programming & Query Languages",
        "definition": "Use Python for scripting, automation and data processing.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand Python data types, syntax rules, and variable scoping.",
                    "Implement conditional logic (if-elif-else) and structured loops (for, while).",
                    "Define modular functions with arguments and return values.",
                    "Perform basic file input/output operations.",
                ],
                "concepts_and_subskills": [
                    "Integers, Floats, Strings, Booleans",
                    "Lists, Tuples, Dictionaries, Sets",
                    "Control Flow and Range iteration",
                    "Built-in functions (len, print, input)",
                    "Basic File I/O (open, read, write)",
                ],
                "practical_exercises": [
                    {
                        "title": "CLI Data Processor",
                        "description": "Write a command-line arithmetic evaluator with input validation and loop control.",
                        "task_type": "coding_exercise",
                    }
                ],
                "expected_performance": "Writes working Python scripts under direct guidance without basic syntax errors.",
                "assessment_criteria": [
                    "Code executes without IndentationError or TypeError",
                    "Variables follow PEP 8 conventions",
                    "Functions accept parameters and return expected data",
                ],
                "evidence_of_proficiency": "Executable Python script demonstrating control flow and data structure manipulation.",
                "estimated_learning_hours": 15.0,
            },
            2: {
                "learning_outcomes": [
                    "Design and instantiate object-oriented classes with encapsulation.",
                    "Handle runtime anomalies gracefully using try-except-finally blocks.",
                    "Leverage Python list/dict comprehensions and generator expressions.",
                    "Structure modular multi-file packages with __init__.py.",
                ],
                "concepts_and_subskills": [
                    "Class definitions, instance attributes, self parameter",
                    "Inheritance and super() calls",
                    "Exception hierarchies and custom exception classes",
                    "List/dict comprehensions",
                    "Standard library (os, sys, json, datetime)",
                ],
                "practical_exercises": [
                    {
                        "title": "OOP Inventory Manager",
                        "description": "Implement Item and Inventory classes with JSON serialization and custom exception handling.",
                        "task_type": "oop_project",
                    }
                ],
                "expected_performance": "Writes modular object-oriented Python code autonomously with standard error handling and PEP 8 conformity.",
                "assessment_criteria": [
                    "Correct class hierarchy and encapsulation",
                    "Robust exception handling with specific types",
                    "Idiomatic comprehension usage without nested complexity",
                ],
                "evidence_of_proficiency": "Multi-module repository with unit tests testing class behavior and error conditions.",
                "estimated_learning_hours": 25.0,
            },
            3: {
                "learning_outcomes": [
                    "Build asynchronous I/O workflows using asyncio and coroutines.",
                    "Create advanced function decorators and context managers.",
                    "Write comprehensive automated test suites using pytest and mocking fixtures.",
                    "Implement robust type annotations with typing and pydantic.",
                ],
                "concepts_and_subskills": [
                    "asyncio, async/await, Tasks, Event Loops",
                    "Decorators (*args, **kwargs, functools.wraps)",
                    "Context managers (__enter__, __exit__)",
                    "pytest fixtures, monkeypatch, pytest-asyncio",
                    "Type hints and Pydantic validation",
                ],
                "practical_exercises": [
                    {
                        "title": "Asynchronous Batch Ingestion Service",
                        "description": "Construct an asynchronous pipeline that queries REST APIs concurrently and writes records to database.",
                        "task_type": "async_service",
                    }
                ],
                "expected_performance": "Develops production-grade asynchronous services, robust pytest test suites, and typed domain models.",
                "assessment_criteria": [
                    "Non-blocking async concurrency",
                    "Clean test coverage with mocked external dependencies",
                    "Strict type hinting without runtime type errors",
                ],
                "evidence_of_proficiency": "Production service package with >=85% test coverage and static type compliance.",
                "estimated_learning_hours": 35.0,
            },
            4: {
                "learning_outcomes": [
                    "Profile and optimize memory consumption and CPU execution using cProfile and memory_profiler.",
                    "Implement multi-process parallelism bypassing Python GIL using multiprocessing and concurrent.futures.",
                    "Design enterprise application architectures using Dependency Injection, Repository patterns, and FastAPI.",
                ],
                "concepts_and_subskills": [
                    "cProfile, Py-Spy, memory_profiler",
                    "GIL mechanics, multiprocessing, ProcessPoolExecutor",
                    "Descriptors (__get__, __set__), Metaclasses",
                    "C-extensions / Cython / PyO3 bindings",
                    "Clean Architecture / Hexagonal patterns",
                ],
                "practical_exercises": [
                    {
                        "title": "High-Throughput Data Streaming Engine",
                        "description": "Profile a CPU-bound ETL script, refactor to multi-process streaming with zero-copy memory mapping, achieving 5x throughput.",
                        "task_type": "performance_refactor",
                    }
                ],
                "expected_performance": "Engineers high-throughput, low-latency Python backends, profiles memory/CPU bottlenecks, and architects maintainable codebases.",
                "assessment_criteria": [
                    "Measurable performance improvement (>3x throughput)",
                    "Zero memory leaks or uncontrolled zombie processes",
                    "Clean domain architecture",
                ],
                "evidence_of_proficiency": "Benchmarked performance optimization report with flamegraphs and profiling telemetry.",
                "estimated_learning_hours": 45.0,
            },
            5: {
                "learning_outcomes": [
                    "Establish organization-wide Python engineering standards, packaging guidelines, and toolchains.",
                    "Architect mission-critical distributed Python platforms handling millions of daily events.",
                    "Contribute to open-source Python runtimes, CPython internals, or major ecosystem libraries.",
                    "Drive technical roadmaps for Python adoption and microservice infrastructure.",
                ],
                "concepts_and_subskills": [
                    "CPython internals (AST, bytecode, eval loop)",
                    "Enterprise Python packaging (PyPI, PEP 517/518, uv/poetry)",
                    "Distributed consensus & messaging (Celery, Kafka, Temporal)",
                    "Language governance and PEP standards",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Python Platform Standards & SDK",
                        "description": "Design and publish an internal core framework SDK with standardized telemetry, authentication, and database pooling.",
                        "task_type": "platform_sdk",
                    }
                ],
                "expected_performance": "Distinguished Python engineer setting engineering standards, authoring internal frameworks, and governing enterprise architectures.",
                "assessment_criteria": [
                    "Cross-team adoption of platform standards",
                    "High reliability and security compliance across services",
                    "Architectural governance and mentorship",
                ],
                "evidence_of_proficiency": "Enterprise Python Framework Specification and Core SDK Repository.",
                "estimated_learning_hours": 55.0,
            },
        },
    },
    "S013": {
        "id": "S013",
        "name": "Java",
        "category": "Programming & Query Languages",
        "definition": "Develop applications using the Java programming language.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand Java primitive types, objects, classes, and main method execution.",
                    "Write control structures, loops, and array manipulation routines.",
                    "Compile and run Java code using javac and Maven/Gradle basic commands.",
                ],
                "concepts_and_subskills": [
                    "JDK vs JRE",
                    "Primitive types vs Object references",
                    "Control statements (if, switch, for, while)",
                    "Arrays and ArrayList",
                    "Basic methods and packages",
                ],
                "practical_exercises": [
                    {
                        "title": "Banking Account Balance Calculator",
                        "description": "Write a CLI Java program modeling a BankAccount with deposit and withdraw methods.",
                        "task_type": "coding_exercise",
                    }
                ],
                "expected_performance": "Compiles and executes basic Java programs adhering to Java naming conventions.",
                "assessment_criteria": [
                    "Clean compilation without warnings",
                    "Correct access modifier usage",
                    "Accurate control flow",
                ],
                "evidence_of_proficiency": "Compiled Java class source files with unit tests.",
                "estimated_learning_hours": 15.0,
            },
            2: {
                "learning_outcomes": [
                    "Implement Java OOP principles (Polymorphism, Interfaces, Abstract Classes).",
                    "Utilize Java Collections Framework (List, Map, Set) and Generics.",
                    "Handle checked and unchecked exceptions with try-catch-finally and try-with-resources.",
                ],
                "concepts_and_subskills": [
                    "Interfaces vs Abstract Classes",
                    "Collections (HashMap, ArrayList, HashSet)",
                    "Generics (<T>)",
                    "Checked vs Runtime Exceptions",
                    "try-with-resources (AutoCloseable)",
                ],
                "practical_exercises": [
                    {
                        "title": "Generic Transaction Ledger",
                        "description": "Implement a generic ledger managing transaction entities with sorting and duplicate prevention.",
                        "task_type": "oop_project",
                    }
                ],
                "expected_performance": "Builds modular Java modules using Collections and robust exception handling.",
                "assessment_criteria": [
                    "Correct Collections choice for lookup complexity",
                    "Idiomatic Generics implementation",
                    "Clean resource management",
                ],
                "evidence_of_proficiency": "Multi-class Java package with Maven build and JUnit 5 tests.",
                "estimated_learning_hours": 25.0,
            },
            3: {
                "learning_outcomes": [
                    "Write modern Java using Streams API, Lambdas, and Optional.",
                    "Build RESTful microservices using Spring Boot, Spring Data JPA, and Hibernate.",
                    "Manage multi-threaded execution using Java Concurrency (ExecutorService, CompletableFuture, ConcurrentHashMap).",
                ],
                "concepts_and_subskills": [
                    "Java Streams (map, filter, collect)",
                    "Spring Boot auto-configuration",
                    "JPA entity mappings & transaction boundaries",
                    "Thread pools & ExecutorService",
                    "CompletableFuture async composition",
                ],
                "practical_exercises": [
                    {
                        "title": "Spring Boot Payment Service",
                        "description": "Build a Spring Boot service with JPA persistence, asynchronous webhook notifications, and JUnit tests.",
                        "task_type": "service_project",
                    }
                ],
                "expected_performance": "Develops production-ready Spring Boot microservices with concurrent execution and persistence.",
                "assessment_criteria": [
                    "Thread-safe concurrent data access",
                    "Proper JPA relationship fetching without N+1 queries",
                    "Comprehensive test coverage",
                ],
                "evidence_of_proficiency": "Tested Spring Boot service repository with integration test suite.",
                "estimated_learning_hours": 35.0,
            },
            4: {
                "learning_outcomes": [
                    "Tune JVM garbage collection (G1GC, ZGC) and diagnose memory leaks using heap dumps and JProfiler.",
                    "Design reactive microservices using Spring WebFlux or Project Reactor.",
                    "Optimize high-concurrency lock-free structures and Virtual Threads (Project Loom).",
                ],
                "concepts_and_subskills": [
                    "JVM memory model (Metaspace, Heap generations)",
                    "GC tuning & thread dumps",
                    "Virtual Threads & structured concurrency",
                    "Non-blocking reactive streams",
                    "Distributed caching (Redis, Hazelcast)",
                ],
                "practical_exercises": [
                    {
                        "title": "High-Throughput Order Ingestion Engine",
                        "description": "Refactor a synchronous Spring API to Virtual Threads, benchmark throughput, and tune G1GC latency under load.",
                        "task_type": "performance_tuning",
                    }
                ],
                "expected_performance": "Diagnoses low-level JVM bottlenecks, memory leaks, and architects high-concurrency systems.",
                "assessment_criteria": [
                    "Elimination of stop-the-world GC pauses",
                    "Sub-10ms response latency under heavy load",
                    "Zero thread deadlocks",
                ],
                "evidence_of_proficiency": "JVM performance benchmark report with heap analysis and thread profiles.",
                "estimated_learning_hours": 45.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise-scale distributed Java platforms spanning multi-cloud regions.",
                    "Establish enterprise Java framework standards, security policies, and modernization roadmaps.",
                    "Lead domain-driven design (DDD) modeling and event-driven architecture across engineering squads.",
                ],
                "concepts_and_subskills": [
                    "Enterprise Architecture (DDD, Hexagonal)",
                    "Distributed consensus (Kafka, gRPC)",
                    "Zero-trust microservices security (mTLS, OAuth2)",
                    "Enterprise modernization & cloud-native migration",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Banking Platform Architecture",
                        "description": "Design an enterprise multi-region core banking architecture with distributed transactional saga pattern.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Chief Java Architect setting organization-wide distributed architecture and engineering standards.",
                "assessment_criteria": [
                    "High-availability 99.999% uptime architecture",
                    "Strict enterprise security compliance",
                    "Clean domain boundary segregation",
                ],
                "evidence_of_proficiency": "Enterprise Architecture Blueprint and Technical Strategy Document.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S014": {
        "id": "S014",
        "name": "JavaScript",
        "category": "Programming & Query Languages",
        "definition": "Develop interactive web applications using JavaScript.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand JavaScript primitive types, variables (const, let), and scoping rules.",
                    "Manipulate HTML DOM elements, attach event listeners, and handle form input.",
                    "Write basic control flow, functions, and array iterations.",
                ],
                "concepts_and_subskills": [
                    "Variables (const, let, var)",
                    "DOM selection (querySelector, addEventListener)",
                    "Event bubbling",
                    "Template literals",
                    "Array methods (forEach, map, filter)",
                ],
                "practical_exercises": [
                    {
                        "title": "Interactive Form Validator",
                        "description": "Build an HTML/JS form validating email format and password matching dynamically on change.",
                        "task_type": "frontend_script",
                    }
                ],
                "expected_performance": "Writes working client-side JavaScript manipulating the DOM without console errors.",
                "assessment_criteria": [
                    "Clean DOM event handling",
                    "Zero runtime uncaught exceptions",
                    "Proper scoping with const/let",
                ],
                "evidence_of_proficiency": "Functional interactive web page with vanilla JavaScript logic.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Manage asynchronous workflows using Promises and async/await.",
                    "Fetch and consume remote JSON REST APIs using fetch().",
                    "Master JavaScript closures, prototypes, and ES6+ modules (import/export).",
                ],
                "concepts_and_subskills": [
                    "Promises (then, catch, finally)",
                    "async/await",
                    "fetch() API & JSON parsing",
                    "Closures & lexical scope",
                    "ES Modules (import/export)",
                ],
                "practical_exercises": [
                    {
                        "title": "Weather Data Dashboard",
                        "description": "Fetch live weather data from open REST API and render dynamic forecast cards with error handling.",
                        "task_type": "api_client",
                    }
                ],
                "expected_performance": "Autonomously writes asynchronous modular JavaScript fetching and processing remote data.",
                "assessment_criteria": [
                    "Robust async error handling",
                    "Clean modular code separation",
                    "Proper DOM updating without memory leaks",
                ],
                "evidence_of_proficiency": "Modular JavaScript application consuming external REST APIs.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Understand the JavaScript Event Loop, microtasks, macrotasks, and call stack execution.",
                    "Implement functional programming patterns (currying, composition, immutability).",
                    "Author unit test suites using Jest or Vitest with mock functions and fake timers.",
                ],
                "concepts_and_subskills": [
                    "Event Loop (Microtasks vs Macrotasks)",
                    "Promise.all, allSettled, race",
                    "Immutability & Object.freeze",
                    "Unit testing with Jest/Vitest",
                    "Web Storage & Cookie management",
                ],
                "practical_exercises": [
                    {
                        "title": "Async State Store & Pub/Sub",
                        "description": "Create an in-browser state store with pub/sub event bus and full Jest test suite.",
                        "task_type": "library_module",
                    }
                ],
                "expected_performance": "Writes tested, high-reliability JavaScript leveraging advanced asynchronous patterns.",
                "assessment_criteria": [
                    "Deep understanding of Event Loop execution order",
                    "Complete test coverage for async edge cases",
                    "Pure function discipline",
                ],
                "evidence_of_proficiency": "Published or bundled JavaScript utility library with test suite.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Profile and optimize browser runtime performance, memory usage, and garbage collection.",
                    "Optimize rendering performance: debouncing, throttling, requestAnimationFrame, and Web Workers.",
                    "Implement secure client architectures protecting against XSS, CSRF, and prototype pollution.",
                ],
                "concepts_and_subskills": [
                    "Chrome DevTools Performance & Memory profilers",
                    "V8 hidden classes & inline caches",
                    "Web Workers & multithreaded JS",
                    "Debouncing, throttling, rAF",
                    "Prototype pollution defenses & CSP",
                ],
                "practical_exercises": [
                    {
                        "title": "60fps Large Data Virtualizer",
                        "description": "Build a smooth 60fps virtual scroll list rendering 50,000 records using Web Workers and requestAnimationFrame.",
                        "task_type": "performance_project",
                    }
                ],
                "expected_performance": "Diagnoses complex memory leaks, optimizes V8 execution speed, and enforces web security.",
                "assessment_criteria": [
                    "Zero jank 60fps frame rate",
                    "Elimination of detached DOM tree memory leaks",
                    "Hardened security posture",
                ],
                "evidence_of_proficiency": "Performance profiling report showing frame rate optimization and heap snapshot reduction.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise frontend platforms, micro-frontends, and build toolchains.",
                    "Contribute to ECMAScript standard proposals, web specifications, or compiler toolchains.",
                    "Establish organization-wide JavaScript guidelines, code quality gates, and security policies.",
                ],
                "concepts_and_subskills": [
                    "Micro-frontends architecture (Module Federation)",
                    "AST transformation (Babel, SWC)",
                    "V8 engine compilation pipeline",
                    "Enterprise frontend security & performance governance",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Micro-Frontend Architecture",
                        "description": "Design and implement a federated micro-frontend shell hosting multiple autonomous engineering applications.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal web architect setting technical vision, toolchains, and security governance for enterprise web systems.",
                "assessment_criteria": [
                    "Clean runtime boundary isolation",
                    "Optimal bundle delivery and zero version conflicts",
                    "Industry-leading security conformity",
                ],
                "evidence_of_proficiency": "Enterprise Web Platform Standards and Architecture Blueprint.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S015": {
        "id": "S015",
        "name": "TypeScript",
        "category": "Programming & Query Languages",
        "definition": "Build typed JavaScript applications using TypeScript.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand TypeScript types (string, number, boolean, arrays, any, unknown).",
                    "Define interfaces and type aliases for structured domain objects.",
                    "Configure basic tsconfig.json and compile TypeScript code.",
                ],
                "concepts_and_subskills": [
                    "Basic types & type annotations",
                    "Interfaces vs Type Aliases",
                    "Union types (|)",
                    "Optional properties (?)",
                    "tsconfig.json basics",
                ],
                "practical_exercises": [
                    {
                        "title": "Typed User Profile Model",
                        "description": "Define TypeScript interfaces for a multi-tenant user profile with strict typing.",
                        "task_type": "typing_exercise",
                    }
                ],
                "expected_performance": "Writes valid TypeScript code applying type annotations and interfaces without any.",
                "assessment_criteria": [
                    "Compilation with zero type errors",
                    "Minimal reliance on any",
                    "Proper interface definitions",
                ],
                "evidence_of_proficiency": "Strongly-typed TypeScript module compiling cleanly under tsc.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Implement TypeScript Generics for reusable functions and interfaces.",
                    "Use Type Narrowing, Type Guards, and Discriminated Unions.",
                    "Leverage built-in utility types (Partial, Required, Readonly, Pick, Omit).",
                ],
                "concepts_and_subskills": [
                    "Generics (<T>)",
                    "Discriminated Unions (tagged unions)",
                    "Type guards (typeof, instanceof, is)",
                    "Utility types (Partial, Pick, Omit, Record)",
                    "Strict null checks",
                ],
                "practical_exercises": [
                    {
                        "title": "Typed API Response Envelope",
                        "description": "Create a generic ApiResponse<T> envelope with discriminated Success/Failure union types.",
                        "task_type": "typing_project",
                    }
                ],
                "expected_performance": "Autonomously builds robust, generic TypeScript modules with safe type narrowing.",
                "assessment_criteria": [
                    "Idiomatic use of Generics",
                    "Exhaustive switch check on discriminated unions",
                    "Strict mode compliance",
                ],
                "evidence_of_proficiency": "Generic TypeScript library module with comprehensive test suite.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Author advanced conditional types (T extends U ? X : Y) and infer keyword expressions.",
                    "Create Mapped Types and template literal types for dynamic property keys.",
                    "Integrate runtime type validation libraries (Zod, ArkType) with static types.",
                ],
                "concepts_and_subskills": [
                    "Conditional types & infer keyword",
                    "Mapped types (keyof, [K in keyof T])",
                    "Template literal types",
                    "Zod / runtime validation inference",
                    "Declaration files (.d.ts)",
                ],
                "practical_exercises": [
                    {
                        "title": "Type-Safe Routing & Event Schema",
                        "description": "Build an event bus using template literal types and Zod schemas guaranteeing end-to-end payload typing.",
                        "task_type": "advanced_typing",
                    }
                ],
                "expected_performance": "Designs advanced type-level abstractions, eliminating entire classes of runtime errors.",
                "assessment_criteria": [
                    "Correct type inference without type assertions (as)",
                    "Seamless static and runtime type synchronization",
                    "Clean generic constraints",
                ],
                "evidence_of_proficiency": "Type-safe SDK with auto-generated types and runtime validation.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Build complex type-level programming utilities, recursive types, and tuple manipulations.",
                    "Optimize TypeScript compiler performance (tsc) in large monorepos (project references).",
                    "Author custom ESLint rules and TypeScript AST transformer plugins.",
                ],
                "concepts_and_subskills": [
                    "Recursive types & tuple manipulation",
                    "Compiler API and TypeScript AST",
                    "Monorepo Project References",
                    "Type-checking latency profiling",
                    "Branded types & nominal typing",
                ],
                "practical_exercises": [
                    {
                        "title": "Monorepo Type Checking Optimization",
                        "description": "Profile and optimize tsc compilation time in a 50-package monorepo, cutting build times by 60%.",
                        "task_type": "compiler_optimization",
                    }
                ],
                "expected_performance": "Optimizes monorepo type-check performance and authors complex type utilities.",
                "assessment_criteria": [
                    "Measurable reduction in tsc compile time",
                    "Safe nominal typing preventing primitive mixing",
                    "Maintainable complex type definitions",
                ],
                "evidence_of_proficiency": "Optimized monorepo configuration with benchmark report.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Establish enterprise TypeScript governance, strictness tiers, and toolchains.",
                    "Contribute to TypeScript compiler development or author major typing libraries (DefinitelyTyped).",
                    "Guide architectural transition to end-to-end type safety from database to browser.",
                ],
                "concepts_and_subskills": [
                    "TypeScript language architecture",
                    "Enterprise full-stack type-safety (tRPC, Prisma, OpenAPI-TS)",
                    "Strictness governance & legacy migration",
                    "Open-source typing stewardship",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise End-to-End Type Safety Blueprint",
                        "description": "Architect a unified schema-driven type pipeline sharing types across backend microservices and frontend clients.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal TypeScript architect establishing organization-wide type-safety strategies and compiler toolchains.",
                "assessment_criteria": [
                    "Complete type synchronization across stack",
                    "Zero manual duplicate type definitions",
                    "High developer velocity and zero regression defects",
                ],
                "evidence_of_proficiency": "Enterprise Type-Safety Architecture Blueprint and Core Config Packages.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S045": {
        "id": "S045",
        "name": "SAS (Base / Enterprise Guide)",
        "category": "Programming & Query Languages",
        "definition": "Prepare, analyse and report data using SAS programs and SAS Enterprise Guide.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand SAS session environment, libraries (LIBNAME), and dataset structures.",
                    "Write basic DATA steps to import, subset, and filter data with IF-THEN logic.",
                    "Generate standard summary reports using PROC PRINT and PROC MEANS.",
                ],
                "concepts_and_subskills": [
                    "LIBNAME statements",
                    "DATA step processing (SET, KEEP, DROP)",
                    "IF-THEN/ELSE conditional logic",
                    "PROC PRINT & PROC MEANS",
                    "SAS Log inspection for errors and warnings",
                ],
                "practical_exercises": [
                    {
                        "title": "Clinical Cohort Summary",
                        "description": "Import raw CSV records into SAS dataset and output summary demographics using PROC MEANS.",
                        "task_type": "sas_script",
                    }
                ],
                "expected_performance": "Writes error-free Base SAS DATA steps and standard procedures under supervision.",
                "assessment_criteria": [
                    "Clean SAS log with zero errors or uninitialized variable warnings",
                    "Accurate dataset subsetting",
                    "Correct PROC syntax",
                ],
                "evidence_of_proficiency": "Executed SAS program and accompanying clean execution log.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Combine datasets using MERGE and SET with BY-group processing.",
                    "Execute relational database queries using PROC SQL.",
                    "Build automated projects and process flows within SAS Enterprise Guide.",
                ],
                "concepts_and_subskills": [
                    "DATA step MERGE with BY statement",
                    "IN= variable tracking",
                    "PROC SQL (SELECT, JOIN, GROUP BY)",
                    "PROC FREQ and PROC SUMMARY",
                    "SAS Enterprise Guide project flows",
                ],
                "practical_exercises": [
                    {
                        "title": "Transaction Reconciliation Flow",
                        "description": "Merge banking transactions with customer master data using PROC SQL and generate discrepancy audit reports.",
                        "task_type": "sas_project",
                    }
                ],
                "expected_performance": "Autonomously merges complex datasets and builds Enterprise Guide reporting flows.",
                "assessment_criteria": [
                    "Accurate join cardinality without duplicate records",
                    "Effective use of PROC SQL for database queries",
                    "Clean Enterprise Guide flow documentation",
                ],
                "evidence_of_proficiency": "Documented SAS Enterprise Guide project with reconciled output datasets.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Author dynamic reusable programs using the SAS Macro Facility (%MACRO, %LET, CALL SYMPUTX).",
                    "Design automated regulatory and statistical reporting outputs with ODS (Output Delivery System).",
                    "Implement data validation checks and automated anomaly logging.",
                ],
                "concepts_and_subskills": [
                    "SAS Macro Language (%MACRO, %MEND, %DO)",
                    "Macro variables and symbol tables",
                    "CALL SYMPUTX and RESOLVE",
                    "ODS (PDF, Excel, HTML destination formatting)",
                    "Macro debugging (%PUT, MPRINT, SYMBOLGEN)",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated Regulatory Risk Reporting Macro",
                        "description": "Write a parameterized SAS macro that iterates through regulatory reporting periods and generates formatted Excel tables.",
                        "task_type": "macro_development",
                    }
                ],
                "expected_performance": "Develops parameterized SAS macros and publication-quality ODS reports.",
                "assessment_criteria": [
                    "Idempotent macro execution across varying parameters",
                    "Clean macro symbol table management",
                    "Professional ODS styling",
                ],
                "evidence_of_proficiency": "Tested SAS macro library with sample parameter execution reports.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize large-scale SAS execution time and I/O using indexing, SASFILE, and COMPRESS.",
                    "Integrate SAS with enterprise databases using SAS/ACCESS pass-through queries.",
                    "Establish automated batch job scheduling and error-trapping routines.",
                ],
                "concepts_and_subskills": [
                    "SAS/ACCESS SQL Explicit Pass-Through",
                    "Dataset compression & indexing",
                    "BUFFSIZE and HASH objects in DATA step",
                    "Batch scheduling & return code validation",
                    "Memory optimization (WORK library management)",
                ],
                "practical_exercises": [
                    {
                        "title": "High-Volume Transaction Pipeline Optimization",
                        "description": "Refactor a 4-hour SAS reporting job using SQL Pass-Through and Hash object lookups, reducing runtime to 25 minutes.",
                        "task_type": "performance_tuning",
                    }
                ],
                "expected_performance": "Optimizes enterprise SAS pipelines, tunes memory and I/O, and enforces SQL pass-through best practices.",
                "assessment_criteria": [
                    "Measurable >5x runtime reduction",
                    "Pushdown of query processing to database engine",
                    "Zero unhandled batch failures",
                ],
                "evidence_of_proficiency": "SAS Performance Tuning Audit Report with benchmark comparisons.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise SAS analytics environments and cloud migration roadmaps (SAS Viya / Cloud).",
                    "Govern statistical programming validation standards (21 CFR Part 11, Basel regulatory compliance).",
                    "Direct enterprise data governance, model validation, and modernization of legacy SAS codebases.",
                ],
                "concepts_and_subskills": [
                    "SAS Viya cloud architecture",
                    "Regulatory compliance (FDA 21 CFR Part 11, Basel III)",
                    "Enterprise analytics governance",
                    "Legacy SAS to Python/SQL modernization strategy",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise SAS Governance & Cloud Migration Plan",
                        "description": "Author a comprehensive governance and cloud migration architecture transitioning on-premises SAS to cloud-native platforms.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal SAS analytics architect governing enterprise validation standards and modern cloud analytics strategies.",
                "assessment_criteria": [
                    "Complete regulatory audit compliance",
                    "Cost-effective cloud modernization path",
                    "Rigorous version control and validation protocols",
                ],
                "evidence_of_proficiency": "Enterprise Analytics Platform Governance and Modernization Blueprint.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S046": {
        "id": "S046",
        "name": "Excel VBA Macros",
        "category": "Programming & Query Languages",
        "definition": "Automate spreadsheet tasks by writing VBA macros.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Record, inspect, and execute simple Excel macros using the Developer tab.",
                    "Understand the Visual Basic Editor (VBE), modules, and Sub procedures.",
                    "Modify recorded VBA code to change cell selections, values, and formatting.",
                ],
                "concepts_and_subskills": [
                    "Excel Macro Recorder",
                    "Visual Basic Editor (VBE)",
                    "Range and Cells objects",
                    "Basic Sub syntax",
                    "Macro-enabled workbooks (.xlsm)",
                ],
                "practical_exercises": [
                    {
                        "title": "Formatting Automation Macro",
                        "description": "Record and clean a macro that applies standard corporate header styling and number formatting to raw data tables.",
                        "task_type": "vba_script",
                    }
                ],
                "expected_performance": "Records and modifies simple VBA macros to automate repetitive formatting tasks.",
                "assessment_criteria": [
                    "Macro runs cleanly without runtime error 1004",
                    "Elimination of unnecessary Select statements",
                    "Proper saving in .xlsm format",
                ],
                "evidence_of_proficiency": "Working macro-enabled Excel workbook with automated formatting.",
                "estimated_learning_hours": 10.0,
            },
            2: {
                "learning_outcomes": [
                    "Write custom VBA procedures from scratch using loops (For Each, Do While) and conditional branching.",
                    "Manipulate worksheets, workbooks, and ranges dynamically.",
                    "Implement basic error trapping using On Error Resume Next and On Error GoTo.",
                ],
                "concepts_and_subskills": [
                    "For Each cell In Range / For Next loops",
                    "If-Then-Else branching",
                    "Workbooks and Worksheets collections",
                    "On Error GoTo error handling",
                    "ScreenUpdating and Calculation optimization",
                ],
                "practical_exercises": [
                    {
                        "title": "Multi-Sheet Consolidator",
                        "description": "Write a VBA Sub looping through 12 department tabs to copy and consolidate totals into an executive summary sheet.",
                        "task_type": "automation_macro",
                    }
                ],
                "expected_performance": "Writes autonomous VBA automation scripts looping through multi-sheet datasets with error handling.",
                "assessment_criteria": [
                    "Fast execution with ScreenUpdating turned off",
                    "Accurate data consolidation without overwriting rows",
                    "Clear error trapping",
                ],
                "evidence_of_proficiency": "Multi-sheet workbook with tested data consolidation macro.",
                "estimated_learning_hours": 18.0,
            },
            3: {
                "learning_outcomes": [
                    "Develop interactive UserForms with text boxes, combo boxes, and event handlers.",
                    "Create custom User Defined Functions (UDFs) for Excel formulas.",
                    "Automate external Office applications (Outlook, Word) via OLE Automation.",
                ],
                "concepts_and_subskills": [
                    "UserForm design and modal/modeless display",
                    "User Defined Functions (Function ... End Function)",
                    "VBA Collections and Dictionaries",
                    "Outlook Application automation for email distribution",
                    "File system manipulation (FileSystemObject)",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated Invoice Emailer & Input Form",
                        "description": "Create a UserForm to validate invoice details, save PDF copies, and generate draft Outlook emails automatically.",
                        "task_type": "full_automation",
                    }
                ],
                "expected_performance": "Designs custom user interfaces, User Defined Functions, and cross-application Office automation.",
                "assessment_criteria": [
                    "UserForm input validation preventing invalid entries",
                    "Seamless cross-application automation",
                    "Clean modular code structure",
                ],
                "evidence_of_proficiency": "Interactive VBA application with custom UserForms and automated distribution.",
                "estimated_learning_hours": 28.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize VBA execution performance using memory arrays rather than cell-by-cell manipulation.",
                    "Integrate external data via ADO/DAO SQL connections to databases.",
                    "Implement custom class modules (.cls) with properties and methods in VBA.",
                ],
                "concepts_and_subskills": [
                    "Variant array in-memory processing",
                    "ADO (ActiveX Data Objects) connection to SQL Server/Postgres",
                    "VBA Class Modules (Property Get/Let)",
                    "Windows API calls (FindWindow, SendMessage)",
                    "Workbook security and digital signing",
                ],
                "practical_exercises": [
                    {
                        "title": "High-Speed In-Memory Data Transformer",
                        "description": "Refactor a slow cell-looping macro (10 min) into an in-memory 2D array transformer completing in <3 seconds.",
                        "task_type": "performance_refactor",
                    }
                ],
                "expected_performance": "Builds high-speed in-memory data processing routines and integrates Excel directly with relational databases.",
                "assessment_criteria": [
                    "Measurable >20x speedup via array processing",
                    "Clean database connection and recordset management",
                    "Robust class module encapsulation",
                ],
                "evidence_of_proficiency": "Enterprise Excel tool with ADO database integration and class modules.",
                "estimated_learning_hours": 38.0,
            },
            5: {
                "learning_outcomes": [
                    "Govern organization-wide spreadsheet automation risk and legacy VBA modernization.",
                    "Establish migration pathways transitioning complex VBA tools to modern Python, Power Automate, or web applications.",
                    "Enforce corporate spreadsheet security, digital signatures, and auditability standards.",
                ],
                "concepts_and_subskills": [
                    "EUC (End User Computing) risk governance",
                    "VBA to Python/Office Scripts modernization strategy",
                    "Digital code signing and macro security policies",
                    "Automated spreadsheet audit and regression validation",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise EUC De-risking & Modernization Plan",
                        "description": "Audit mission-critical financial VBA models, assess operational risk, and engineer an automated migration to Python/Power Automate.",
                        "task_type": "governance_blueprint",
                    }
                ],
                "expected_performance": "Senior automation architect establishing enterprise EUC governance and driving modernization away from legacy VBA.",
                "assessment_criteria": [
                    "Complete EUC risk remediation",
                    "Smooth transition to modern server-side automation",
                    "Comprehensive audit and compliance documentation",
                ],
                "evidence_of_proficiency": "Enterprise Spreadsheet Risk Governance Framework and Modernization Roadmap.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
    "S053": {
        "id": "S053",
        "name": "Python 2",
        "category": "Programming & Query Languages",
        "definition": "Write and maintain code in Python 2, which reached end of life in January 2020.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Identify legacy Python 2 syntax differences (print statement, integer division, unicode literals).",
                    "Run existing Python 2.7 scripts in legacy environments.",
                    "Understand end-of-life status and security risks of unpatched Python 2 interpreters.",
                ],
                "concepts_and_subskills": [
                    "print statement vs function",
                    "Integer division (5/2 = 2)",
                    "xrange vs range",
                    "raw_input vs input",
                    "Python 2 EOL timeline (Jan 2020)",
                ],
                "practical_exercises": [
                    {
                        "title": "Legacy Script Inspection",
                        "description": "Inspect and execute a legacy Python 2.7 script in a sandboxed legacy environment.",
                        "task_type": "code_inspection",
                    }
                ],
                "expected_performance": "Safely reads and inspects legacy Python 2 scripts under maintenance constraints.",
                "assessment_criteria": [
                    "Accurate identification of Python 2-specific syntax",
                    "Awareness of security risks",
                    "Controlled execution",
                ],
                "evidence_of_proficiency": "Audit log of identified legacy Python 2 constructs.",
                "estimated_learning_hours": 8.0,
            },
            2: {
                "learning_outcomes": [
                    "Maintain and patch critical bugs in existing legacy Python 2 codebases.",
                    "Handle string vs unicode distinctions (str vs unicode, encode/decode errors).",
                    "Use __future__ imports to write forward-compatible Python 2/3 code.",
                ],
                "concepts_and_subskills": [
                    "from __future__ import print_function, division, unicode_literals",
                    "str vs unicode encoding handling",
                    "has_key() vs in operator",
                    "Standard library reorganization in Python 3",
                ],
                "practical_exercises": [
                    {
                        "title": "Legacy Bug Patching with __future__",
                        "description": "Patch an existing Python 2.7 script using __future__ imports to make it dual-compatible with Python 3.",
                        "task_type": "legacy_patch",
                    }
                ],
                "expected_performance": "Maintains legacy Python 2 applications using forward-compatible syntax.",
                "assessment_criteria": [
                    "Successful bug fix without introducing encoding regressions",
                    "Proper __future__ imports applied",
                    "Forward compatibility",
                ],
                "evidence_of_proficiency": "Patched legacy repository running cleanly in dual Python 2/3 modes.",
                "estimated_learning_hours": 15.0,
            },
            3: {
                "learning_outcomes": [
                    "Execute automated code modernization using 2to3, futurize, and modernize tooling.",
                    "Refactor legacy C-extension bindings and unmaintained third-party dependencies.",
                    "Author unit test suites validating behavior parity between Python 2 and Python 3.",
                ],
                "concepts_and_subskills": [
                    "2to3 automated translation tool",
                    "python-future (futurize / modernize)",
                    "six compatibility library",
                    "Regression testing for numerical parity",
                    "Dependency compatibility auditing (caniusepython3)",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated 2to3 Code Migration",
                        "description": "Run automated modernization tools on a legacy repository, fix resulting syntax incompatibilities, and verify test parity.",
                        "task_type": "migration_project",
                    }
                ],
                "expected_performance": "Executes systematic codebase migration from Python 2 to Python 3 with behavioral parity.",
                "assessment_criteria": [
                    "Zero test regressions between Python 2 and 3 runs",
                    "Clean automated tool application",
                    "Complete dependency audit",
                ],
                "evidence_of_proficiency": "Migrated codebase passing full test suite on modern Python 3.11+.",
                "estimated_learning_hours": 25.0,
            },
            4: {
                "learning_outcomes": [
                    "Lead end-to-end decommissioning and migration of mission-critical Python 2 platforms.",
                    "Refactor low-level legacy C-extensions, socket protocols, and binary serialization (pickle).",
                    "Eliminate security vulnerabilities associated with running unsupported interpreters.",
                ],
                "concepts_and_subskills": [
                    "Pickle protocol compatibility across versions",
                    "C-API refactoring (PyString to PyBytes)",
                    "Legacy binary protocol translation",
                    "Security isolation & containerized decommissioning",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Python 2 Decommissioning Plan",
                        "description": "Migrate an enterprise financial calculation daemon from Python 2 to Python 3, ensuring byte-exact numerical output.",
                        "task_type": "decommissioning_project",
                    }
                ],
                "expected_performance": "Successfully migrates mission-critical enterprise systems off Python 2 with zero downtime.",
                "assessment_criteria": [
                    "Byte-exact numerical parity verified",
                    "Elimination of legacy security attack vectors",
                    "Production cutover without disruption",
                ],
                "evidence_of_proficiency": "Decommissioning verification report and modern Python 3 production deployment.",
                "estimated_learning_hours": 35.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise legacy system retirement and technical debt remediation programs.",
                    "Direct corporate compliance audits confirming complete elimination of EOL software risks.",
                    "Establish policies ensuring future language version upgrade cadences.",
                ],
                "concepts_and_subskills": [
                    "Technical debt governance",
                    "Enterprise EOL software retirement lifecycle",
                    "Regulatory cybersecurity audit compliance",
                    "Long-term technology obsolescence planning",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Technical Debt Retirement Framework",
                        "description": "Formulate corporate technical debt policy and execute complete elimination of legacy interpreters across enterprise.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Executive engineering leader establishing enterprise technical debt retirement and version lifecycle governance.",
                "assessment_criteria": [
                    "100% elimination of unmaintained software across fleet",
                    "Audit and regulatory sign-off",
                    "Sustainable modernization cadence established",
                ],
                "evidence_of_proficiency": "Enterprise Legacy Decommissioning and Technology Obsolescence Governance Policy.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
}

