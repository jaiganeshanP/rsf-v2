"""Curated competency definitions for Technical Methods (S006, S007, S008, S018, S019, S024, S026, S031, S032, S034, S038, S039, S040, S041, S042, S043, S050, S062)."""

from typing import Any

TECHNICAL_METHODS_SKILLS: dict[str, dict[str, Any]] = {
    "S006": {
        "id": "S006", "name": "Statistical Analysis", "category": "Technical Methods",
        "definition": "Apply statistical techniques to analyse data and test hypotheses.",
        "levels": {
            1: {
                "learning_outcomes": ["Calculate summary statistics: mean, median, mode, variance, and standard deviation.", "Identify outliers, skewed distributions, and calculate interquartile ranges.", "Visualize empirical distributions using histograms and box plots."],
                "concepts_and_subskills": ["Measures of central tendency & dispersion", "Normal distribution & z-scores", "Quartiles & IQR outlier detection", "Histograms & Box plots", "Basic correlation (Pearson r)"],
                "practical_exercises": [{"title": "Descriptive Analytics Report", "description": "Compute distribution metrics, identify outliers, and plot distributions for transactional amounts.", "task_type": "statistical_report"}],
                "expected_performance": "Calculates descriptive statistics and visualizes distributions accurately.",
                "assessment_criteria": ["Correct statistical formulas", "Accurate outlier identification", "Clear distribution commentary"],
                "evidence_of_proficiency": "Descriptive statistics workbook with verified metric calculations.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Formulate null and alternative hypotheses, and perform parametric two-sample t-tests.", "Conduct non-parametric tests (Mann-Whitney U, Wilcoxon signed-rank) when normality is violated.", "Interpret p-values, significance thresholds (alpha), and calculate 95% confidence intervals."],
                "concepts_and_subskills": ["Null vs Alternative hypothesis testing", "Two-sample t-test & paired t-test", "Non-parametric tests (Mann-Whitney U)", "p-values and Type I / Type II errors", "Confidence intervals (95% CI)"],
                "practical_exercises": [{"title": "Two-Sample Hypothesis Testing", "description": "Formulate a hypothesis testing whether a new UI layout increased user session duration, evaluating with a two-sample t-test.", "task_type": "hypothesis_test"}],
                "expected_performance": "Autonomously executes hypothesis tests, verifies statistical assumptions, and interprets p-values.",
                "assessment_criteria": ["Rigorous normality and variance homogeneity testing", "Correct statistical test choice", "Accurate p-value interpretation"],
                "evidence_of_proficiency": "Hypothesis testing analysis report with statistical test outputs and conclusions.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Perform Multi-factor Analysis of Variance (ANOVA) and post-hoc Tukey HSD tests.", "Fit and diagnose Ordinary Least Squares (OLS) Multiple Linear Regression and Logistic Regression.", "Evaluate regression diagnostics: multicollinearity (VIF), heteroscedasticity, and residual normality."],
                "concepts_and_subskills": ["One-way and Two-way ANOVA", "Tukey HSD post-hoc analysis", "Multiple Linear Regression (OLS)", "Multicollinearity (Variance Inflation Factor - VIF)", "Residual diagnostics (Q-Q plots, Breusch-Pagan test)"],
                "practical_exercises": [{"title": "Multiple Regression Econometric Model", "description": "Fit an OLS regression predicting loan default risk, test for multicollinearity with VIF, and validate residual normality.", "task_type": "regression_model"}],
                "expected_performance": "Designs multiple regression models, validates statistical assumptions, and performs ANOVA.",
                "assessment_criteria": ["All VIF values < 5 preventing multicollinearity", "Homoscedastic residuals verified", "Mathematically sound regression interpretations"],
                "evidence_of_proficiency": "Econometric regression report with residual diagnostics and coefficient interpretations.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Design and analyze statistically rigorous A/B experiments with power analysis and sample size estimation.", "Control for family-wise error rate in multiple testing using Bonferroni and Benjamini-Hochberg FDR corrections.", "Fit Generalized Linear Models (GLMs) for count and Poisson distributed data."],
                "concepts_and_subskills": ["Statistical Power & Sample Size calculation (G*Power / statsmodels)", "Multiple testing corrections (Bonferroni, Benjamini-Hochberg FDR)", "Generalized Linear Models (GLM - Poisson, Negative Binomial)", "Survival Analysis (Kaplan-Meier, Cox Proportional Hazards)", "Bootstrapping and permutation testing"],
                "practical_exercises": [{"title": "A/B Experimentation Framework with Power Sizing", "description": "Calculate minimum sample size for a conversion experiment, execute A/B analysis with Benjamini-Hochberg correction, and fit a Poisson GLM.", "task_type": "experiment_framework"}],
                "expected_performance": "Directs statistical experimentation, determines sample size requirements, and controls false discovery rates.",
                "assessment_criteria": ["Mathematically sound power calculations preventing underpowered tests", "Strict FDR correction applied across multi-variant tests", "Robust non-linear modeling"],
                "evidence_of_proficiency": "Statistical Experimentation Specification Document and Python analysis repository.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise statistical modeling standards, causal inference frameworks, and Bayesian analysis.", "Apply advanced causal inference techniques: Difference-in-Differences, Instrumental Variables, and Synthetic Controls.", "Govern organization-wide statistical validation under regulatory audit scrutiny."],
                "concepts_and_subskills": ["Causal Inference (Diff-in-Diff, Synthetic Controls, Propensity Score Matching)", "Bayesian Inference (MCMC, PyMC, prior/posterior estimation)", "Enterprise statistical validation governance", "Statutory model audit compliance"],
                "practical_exercises": [{"title": "Enterprise Causal Inference & Quasi-Experimentation Blueprint", "description": "Design an enterprise causal inference framework evaluating the causal revenue impact of a nationwide policy change using Synthetic Controls.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Statistical Authority setting enterprise quantitative standards, causal inference methodologies, and regulatory governance.",
                "assessment_criteria": ["Causal identification assumptions rigorously validated", "Bayesian and frequentist coherence", "Complete regulatory audit sign-off"],
                "evidence_of_proficiency": "Enterprise Causal Inference and Statistical Governance Manual.", "hours": 50.0
            }
        }
    },
    "S007": {
        "id": "S007", "name": "Data Modelling", "category": "Technical Methods",
        "definition": "Design logical data structures, relationships and analytical models.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand entities, attributes, primary keys, and foreign keys.", "Differentiate between conceptual, logical, and physical data models.", "Read and interpret basic Entity-Relationship Diagrams (ERDs)."],
                "concepts_and_subskills": ["Entities, Attributes, Records", "Primary Key & Foreign Key constraints", "Cardinality (1:1, 1:N, N:M)", "Conceptual vs Logical vs Physical models", "Crow's foot ERD notation"],
                "practical_exercises": [{"title": "E-Commerce ERD Diagram", "description": "Draw an Entity-Relationship diagram modeling Customers, Orders, and Products with correct foreign keys and cardinality.", "task_type": "erd_design"}],
                "expected_performance": "Designs clean relational ERDs with appropriate keys and cardinality under supervision.",
                "assessment_criteria": ["Accurate Crow's foot cardinality notation", "Proper foreign key placement", "Zero orphaned tables"],
                "evidence_of_proficiency": "Documented ERD diagram and table schema definition.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Normalize relational schemas up to Third Normal Form (3NF) to eliminate update anomalies.", "Design dimensional models: Star Schemas and Snowflake Schemas with Fact and Dimension tables.", "Resolve Many-to-Many relationships using junction (associative) tables."],
                "concepts_and_subskills": ["Database Normalization (1NF, 2NF, 3NF)", "Functional dependencies and update/delete anomalies", "Star Schema (Fact tables vs Dimension tables)", "Junction tables and composite primary keys", "Surrogate keys vs Natural keys"],
                "practical_exercises": [{"title": "3NF Operational to Star Schema Analytical Model", "description": "Take an unnormalized transaction spreadsheet, decompose to 3NF, and build an analytical Star Schema for reporting.", "task_type": "normalization_project"}],
                "expected_performance": "Autonomously normalizes operational databases to 3NF and designs reporting Star Schemas.",
                "assessment_criteria": ["Complete elimination of transitive dependencies (3NF achieved)", "Fact and dimension boundaries clearly demarcated", "Proper surrogate key usage"],
                "evidence_of_proficiency": "Relational 3NF DDL schema and Star Schema dimensional model specification.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design Kimball dimensional architectures: Conformed Dimensions, Role-Playing Dimensions, and Junk Dimensions.", "Model Slowly Changing Dimensions (SCD Type 1, Type 2, Type 3, Type 4).", "Design Fact table grains: Transaction facts, Periodic Snapshot facts, and Accumulating Snapshot facts."],
                "concepts_and_subskills": ["Kimball Dimensional Modeling methodology", "Conformed Dimensions across business processes", "SCD Type 2 modeling (effective dates, current flag)", "Fact table grain definitions (Transaction vs Snapshot vs Accumulating)", "Degenerate dimensions and Junk dimensions"],
                "practical_exercises": [{"title": "Enterprise Kimball Dimensional Model with SCD Type 2", "description": "Architect an enterprise sales mart with conformed customer dimensions, SCD Type 2 tracking, and an accumulating snapshot fact for order fulfillment.", "task_type": "kimball_architecture"}],
                "expected_performance": "Designs enterprise Kimball dimensional warehouses with conformed dimensions and SCD Type 2 history.",
                "assessment_criteria": ["Unambiguous fact table grain specification", "Clean SCD Type 2 design without overlapping validity intervals", "High reusability of conformed dimensions"],
                "evidence_of_proficiency": "Kimball Enterprise Dimensional Bus Matrix and complete DDL schema.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Model enterprise data using Data Vault 2.0 principles (Hubs, Links, Satellites).", "Design high-performance hybrid data models combining Data Vault raw layers with Kimball marts.", "Implement multi-tenant data modeling with tenant isolation and row-level security."],
                "concepts_and_subskills": ["Data Vault 2.0 architecture (Hubs, Links, Satellites)", "Hash keys (MD5 / SHA-256) for distributed joins", "Auditability and zero-delete ingestion in Data Vault", "Multi-tenant tenant ID isolation models", "Graph data modeling basics (Nodes, Edges, Properties)"],
                "practical_exercises": [{"title": "Data Vault 2.0 Enterprise Ingestion Model", "description": "Model a banking domain using Data Vault 2.0 Hubs (Account, Customer), Links (Transaction), and Satellites with hash keys.", "task_type": "data_vault_model"}],
                "expected_performance": "Architects agile, audit-compliant Data Vault 2.0 models and multi-tenant persistence layers.",
                "assessment_criteria": ["Strict adherence to Data Vault 2.0 standards", "Hash keys enabling parallel asynchronous ingestion", "Zero data loss under source schema changes"],
                "evidence_of_proficiency": "Data Vault 2.0 Schema Specification and Information Mart mapping document.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide semantic models, canonical data models, and corporate data ontology.", "Govern organization-wide data modeling standards, schema governance committees, and naming conventions.", "Direct data architecture modernization across cloud data warehouses, lakehouses, and real-time streaming."],
                "concepts_and_subskills": ["Enterprise Canonical Data Model (CDM)", "Corporate Data Ontology & Taxonomy", "Data Architecture Governance & Review Boards", "Unified Semantic Layer Architecture"],
                "practical_exercises": [{"title": "Enterprise Canonical Data Model & Semantic Architecture", "description": "Formulate the enterprise canonical data model unifying terminology and entities across banking, wealth, and insurance divisions.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Data Architect setting organization-wide canonical data models, modeling governance, and semantic standards.",
                "assessment_criteria": ["Unification of enterprise business terminology across all domains", "Scalable data model supporting petabyte analytics and real-time transactions", "Executive adoption and governance sign-off"],
                "evidence_of_proficiency": "Enterprise Canonical Data Model and Data Architecture Governance Charter.", "hours": 50.0
            }
        }
    },
    "S008": {
        "id": "S008", "name": "ETL Processes", "category": "Technical Methods",
        "definition": "Extract, transform and load data across systems.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the ETL lifecycle: Extract from sources, Transform data structures, Load into targets.", "Write basic Python scripts extracting data from CSV/REST APIs and loading into databases.", "Implement basic data type casting and error logging."],
                "concepts_and_subskills": ["ETL vs ELT concepts", "Data extraction methods", "Type casting and string sanitization", "Relational database insert operations", "Logging execution status and errors"],
                "practical_exercises": [{"title": "CSV-to-Database ETL Script", "description": "Write a Python script that reads a daily transactions CSV, validates data types, and inserts records into a Postgres database.", "task_type": "etl_script"}],
                "expected_performance": "Writes working batch ETL scripts with type validation and error logging under supervision.",
                "assessment_criteria": ["Accurate data extraction without missing rows", "Proper exception handling during database insertion", "Clean execution logging"],
                "evidence_of_proficiency": "Executable Python ETL script with database verification query.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Design idempotent ETL pipelines that can be safely re-run without creating duplicate records.", "Implement staging tables and upsert (MERGE) logic for incremental data loads.", "Validate input data quality and write bad records to quarantine dead-letter tables."],
                "concepts_and_subskills": ["Idempotency principles in data engineering", "Staging table patterns", "Upsert / MERGE statements", "Dead-letter queues / Quarantine tables", "Batch scheduling with cron / Airflow basics"],
                "practical_exercises": [{"title": "Idempotent Daily Delta Ingestion Pipeline", "description": "Build an ETL script that ingests daily delta records into a staging table, validates records, quarantines invalid rows, and executes an idempotent upsert into production.", "task_type": "idempotent_pipeline"}],
                "expected_performance": "Autonomously builds idempotent incremental ETL pipelines with staging and quarantine tables.",
                "assessment_criteria": ["Identical target row count and values after multiple repeated runs", "Invalid records quarantined with detailed error reasons", "Zero duplicate keys"],
                "evidence_of_proficiency": "Tested idempotent ETL pipeline with re-run idempotency test scripts.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Orchestrate complex multi-stage DAGs using Apache Airflow or Prefect with retry policies and alerts.", "Implement Change Data Capture (CDC) pipelines using Debezium or database write-ahead logs.", "Handle backpressure, partitioning, and parallel chunk processing in batch pipelines."],
                "concepts_and_subskills": ["Apache Airflow DAG design (Operators, Sensors, TaskGroups)", "Backfilling and dynamic DAG generation", "Change Data Capture (CDC) mechanics", "Parallel worker execution and thread pooling", "Data lineage tracking"],
                "practical_exercises": [{"title": "Airflow Orchestrated CDC Ingestion DAG", "description": "Construct an Airflow DAG with task dependencies, automated retry backoff, Slack alerting on failure, and incremental CDC processing.", "task_type": "airflow_dag"}],
                "expected_performance": "Designs robust Airflow/Prefect orchestration DAGs with automated retries, CDC, and monitoring.",
                "assessment_criteria": ["Fault-tolerant DAG handling transient network failures with exponential backoff", "Accurate CDC delta capture", "Clear Airflow task dependency visualization"],
                "evidence_of_proficiency": "Production Airflow DAG codebase with passing integration test suite.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Architect real-time streaming ETL pipelines using Apache Kafka, Flink, or Spark Streaming.", "Implement exactly-once processing semantics across streaming sources and analytical sinks.", "Automate data quality testing at runtime using Great Expectations / Soda."],
                "concepts_and_subskills": ["Event streaming (Kafka topics, partitions, consumer groups)", "Exactly-Once Semantics (EOS)", "Stateful stream processing and windowing", "Runtime data quality gates (Great Expectations)", "Schema Registry (Avro / Protobuf) and schema compatibility"],
                "practical_exercises": [{"title": "Real-Time Streaming ETL with Exactly-Once Semantics", "description": "Build a streaming pipeline consuming financial transactions from Kafka, validating schema in Schema Registry, and sink to Iceberg with exactly-once delivery.", "task_type": "streaming_etl"}],
                "expected_performance": "Engineers real-time streaming ETL with exactly-once semantics and automated data quality gates.",
                "assessment_criteria": ["Zero data loss or duplication during consumer failovers", "Sub-second end-to-end streaming latency", "Strict schema compatibility enforcement"],
                "evidence_of_proficiency": "Streaming pipeline repository with load test benchmarks and latency telemetry.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise data integration platforms, hybrid cloud pipelines, and data mesh topologies.", "Establish enterprise data SLA governance, data contracts, and disaster recovery RTO/RPO.", "Direct organizational modernization migrating legacy on-prem ETL to cloud-native platforms."],
                "concepts_and_subskills": ["Enterprise Data Platform Architecture", "Data Mesh and decentralized domain data pipelines", "Data Contracts and upstream/downstream SLAs", "FinOps compute optimization for petabyte ETL"],
                "practical_exercises": [{"title": "Enterprise Data Platform & Mesh Ingestion Blueprint", "description": "Architect a centralized data integration platform processing 20TB daily across 15 domain teams with standardized SLAs and data contracts.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Data Platform Architect setting enterprise ETL standards, streaming architectures, and data mesh governance.",
                "assessment_criteria": ["High-availability 99.99% pipeline uptime architecture", "Clear data contracts preventing breaking schema changes", "Significant infrastructure cost reduction"],
                "evidence_of_proficiency": "Enterprise Data Integration Architecture Blueprint and Data Contract Governance Manual.", "hours": 50.0
            }
        }
    },
    "S018": {
        "id": "S018", "name": "REST API Design", "category": "Technical Methods",
        "definition": "Design and implement RESTful service interfaces.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand REST architectural constraints: client-server, statelessness, and uniform interface.", "Use standard HTTP methods correctly (GET, POST, PUT, DELETE, PATCH).", "Return appropriate HTTP status codes (200, 201, 204, 400, 401, 403, 404, 500)."],
                "concepts_and_subskills": ["HTTP Methods semantics (Idempotency of GET/PUT/DELETE)", "HTTP Status Codes categories (2xx, 3xx, 4xx, 5xx)", "Resource-oriented URL naming (/users, /orders)", "JSON request and response payload structure", "Query parameters vs Path parameters"],
                "practical_exercises": [{"title": "Resourceful Book API Endpoints", "description": "Design resource URLs and HTTP methods for a bookstore API with proper status codes.", "task_type": "api_design"}],
                "expected_performance": "Designs clean, noun-based REST endpoints with appropriate HTTP methods and status codes.",
                "assessment_criteria": ["Noun-based URLs without verbs in paths (/users vs /getUsers)", "Correct HTTP status code selection", "Consistent JSON response structures"],
                "evidence_of_proficiency": "REST API contract specification with sample request/response payloads.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Author comprehensive OpenAPI 3.0 / Swagger specifications defining endpoints, parameters, and schemas.", "Implement standard pagination (cursor-based and limit/offset), filtering, and sorting.", "Design standardized error response envelopes with machine-readable error codes."],
                "concepts_and_subskills": ["OpenAPI 3.0 (YAML schema definitions)", "Pagination strategies (Offset/Limit vs Cursor-based)", "Query parameter filtering (?status=active&sort=-created_at)", "Standard Error Envelopes (RFC 7807 Problem Details)", "Content negotiation (Accept, Content-Type headers)"],
                "practical_exercises": [{"title": "OpenAPI Specification & Paginated Endpoint", "description": "Write a complete OpenAPI 3.0 YAML spec for a customer API featuring cursor pagination and RFC 7807 error responses.", "task_type": "openapi_spec"}],
                "expected_performance": "Autonomously authors complete OpenAPI specifications and implements standard pagination and error models.",
                "assessment_criteria": ["OpenAPI specification validates with zero linter errors", "Cursor pagination preventing duplicate results during concurrent inserts", "Consistent RFC 7807 error responses"],
                "evidence_of_proficiency": "Validated OpenAPI 3.0 YAML specification and mock server implementation.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Implement robust API Versioning strategies (URI path, Header-based, Query param).", "Enforce rate limiting and throttling using Token Bucket / Leaky Bucket algorithms (Redis).", "Implement idempotent mutations using Idempotency-Key headers."],
                "concepts_and_subskills": ["API Versioning (/v1 vs Accept headers)", "Rate limiting (HTTP 429 Too Many Requests, X-RateLimit headers)", "Idempotency-Key header processing for financial transactions", "CORS (Cross-Origin Resource Sharing) security", "Etag and HTTP conditional caching (304 Not Modified)"],
                "practical_exercises": [{"title": "Idempotent Payment API with Rate Limiting", "description": "Design a payment endpoint supporting Idempotency-Key headers with Redis caching and Token Bucket rate limiting.", "task_type": "idempotent_api"}],
                "expected_performance": "Designs resilient APIs with rate limiting, idempotent mutations, and caching headers.",
                "assessment_criteria": ["Zero duplicate charges when same Idempotency-Key is replayed", "Accurate 429 rate limiting under load test", "Clean versioning without breaking existing clients"],
                "evidence_of_proficiency": "Production API route implementation with automated idempotency test suite.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Design enterprise API Gateway policies: authentication (OAuth2 / JWT / mTLS), request validation, and transformation.", "Implement HATEOAS (Hypermedia as the Engine of Application State) for dynamic state transitions.", "Optimize REST payload sizes using field masking (sparse fieldsets) and gzip/brotli compression."],
                "concepts_and_subskills": ["API Gateway integration (Kong, Apigee, AWS API Gateway)", "OAuth2 token validation & scope enforcement", "HATEOAS and HAL specification (JSON-LD)", "Field selection and payload optimization", "Circuit breakers and fallback responses"],
                "practical_exercises": [{"title": "API Gateway Policy Configuration & HATEOAS Model", "description": "Configure an API Gateway routing requests with JWT verification, rate limiting, and author a HATEOAS order management API with dynamic link transitions.", "task_type": "gateway_architecture"}],
                "expected_performance": "Architects enterprise API Gateway policies and designs hypermedia-driven microservice contracts.",
                "assessment_criteria": ["Secure gateway authentication blocking unverified tokens at edge", "Correct HATEOAS links guiding client state transitions", "Measurable latency and payload reduction"],
                "evidence_of_proficiency": "API Gateway configuration repository and verified hypermedia API responses.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise API strategy, API-first development governance, and developer portal ecosystems.", "Govern organization-wide API style guides, breaking change prevention, and deprecation lifecycles.", "Direct multi-protocol API architecture (REST, GraphQL, gRPC, WebSocket) for enterprise ecosystems."],
                "concepts_and_subskills": ["API-First Governance & Enterprise Style Guide", "Automated breaking change detection in CI (openapi-diff)", "Developer Portal and external partner monetization", "Deprecation and Sunset HTTP header governance (RFC 8594)"],
                "practical_exercises": [{"title": "Enterprise API Governance Framework & Style Guide", "description": "Author an enterprise API Style Guide with automated CI linting (Spectral) blocking breaking changes and managing deprecation lifecycles across 100 squads.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal API Architect establishing enterprise API-first strategy, governance standards, and partner developer platforms.",
                "assessment_criteria": ["100% adherence to enterprise API standards across services", "Zero unannounced breaking changes reaching production", "Developer portal enabling rapid partner onboarding"],
                "evidence_of_proficiency": "Enterprise API Design Guide and Automated Spectral Governance Ruleset Repository.", "hours": 50.0
            }
        }
    },
    "S019": {
        "id": "S019", "name": "Automated Testing", "category": "Technical Methods",
        "definition": "Create and maintain automated software tests.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the Testing Pyramid: Unit tests, Integration tests, and End-to-End (E2E) tests.", "Write unit tests using standard assertion libraries (pytest, JUnit, Jest).", "Follow the Arrange-Act-Assert (AAA) testing pattern."],
                "concepts_and_subskills": ["Testing Pyramid concepts", "Unit test anatomy (Arrange, Act, Assert)", "Assertions (assertEqual, expect)", "Running tests via CLI and interpreting test failure logs", "Test naming conventions"],
                "practical_exercises": [{"title": "Calculator & String Utility Unit Tests", "description": "Write a suite of 10 unit tests for business calculation functions using pytest/Jest, covering boundary edge cases.", "task_type": "unit_tests"}],
                "expected_performance": "Writes clear, atomic unit tests covering happy paths and edge cases under supervision.",
                "assessment_criteria": ["Clean Arrange-Act-Assert structure", "Atomic test cases with descriptive test names", "100% passing test execution"],
                "evidence_of_proficiency": "Unit test suite with execution output.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Isolate code under test using Mocks, Stubs, Spies, and Fixtures.", "Test database persistence using in-memory databases or transaction rollback fixtures.", "Measure and analyze line and branch test coverage using coverage.py or Istanbul."],
                "concepts_and_subskills": ["Mocks, Stubs, and Spies (unittest.mock, jest.fn())", "Test Fixtures and teardown hooks (setup/teardown)", "In-memory database testing (SQLite / Testcontainers)", "Code Coverage metrics (Line, Branch, Statement)", "Parameterized tests (@pytest.mark.parametrize)"],
                "practical_exercises": [{"title": "Mocked Service Test Suite with Coverage", "description": "Write unit and integration tests for a service making external HTTP calls, mock responses, and achieve >85% branch coverage.", "task_type": "mocked_tests"}],
                "expected_performance": "Autonomously writes mocked unit tests and integration tests with high code coverage.",
                "assessment_criteria": ["Accurate mock behavior preventing external network calls", "Branch test coverage >=80%", "Parameterized testing of boundary conditions"],
                "evidence_of_proficiency": "Test suite with coverage report showing branch coverage metrics.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Build browser-based End-to-End (E2E) test automation using Playwright or Cypress.", "Implement the Page Object Model (POM) pattern for resilient, maintainable UI tests.", "Diagnose and eliminate test flakiness (handling asynchronous rendering and network waits)."],
                "concepts_and_subskills": ["Playwright / Cypress test automation", "Page Object Model (POM) architecture", "Locator strategies (role-based, text, test-ids)", "Eliminating flakiness (auto-waiting, networkidle elimination)", "Visual regression snapshot testing"],
                "practical_exercises": [{"title": "Playwright Page Object Model E2E Suite", "description": "Build an E2E Playwright test suite automating login, navigation, and form submission using the Page Object Model.", "task_type": "e2e_automation"}],
                "expected_performance": "Develops resilient browser E2E test suites with Page Object Models and zero flakiness.",
                "assessment_criteria": ["Zero hardcoded sleeps (use of auto-waiting locators)", "Clean Page Object Model class encapsulation", "Deterministic test execution across headless browsers"],
                "evidence_of_proficiency": "Playwright test repository with passing test execution report and traces.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Spin up real dependencies in integration tests using Testcontainers (Docker-based databases and brokers).", "Implement Consumer-Driven Contract Testing using Pact to verify microservice API contracts.", "Perform automated load and stress testing using k6 or Locust."],
                "concepts_and_subskills": ["Testcontainers for ephemeral databases and message queues", "Consumer-Driven Contract Testing (Pact)", "Load testing with k6 (Virtual Users, Thresholds, Scenarios)", "Mutation testing (mutmut / Stryker) to evaluate test quality", "Parallel test execution in CI (pytest-xdist)"],
                "practical_exercises": [{"title": "Testcontainers Integration & k6 Load Test Suite", "description": "Write integration tests spinning up ephemeral Postgres containers, and create a k6 load test script verifying p95 latency under 200 concurrent users.", "task_type": "integration_and_load"}],
                "expected_performance": "Engineers containerized integration testing, contract verification, and automated load test suites.",
                "assessment_criteria": ["Isolated ephemeral container teardown after tests", "Contract verification preventing microservice deployment breaking changes", "Clear k6 performance threshold assertions"],
                "evidence_of_proficiency": "Testcontainers test suite and k6 load test report.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise quality engineering strategies, continuous testing gates in CI/CD, and shift-left testing culture.", "Govern organization-wide testing standards, flaky test quarantine policies, and quality metrics.", "Lead Chaos Engineering and resilience verification across enterprise microservice platforms."],
                "concepts_and_subskills": ["Enterprise Quality Engineering Strategy", "Shift-Left & Shift-Right testing methodologies", "Automated flaky test detection and quarantine automation", "Chaos Engineering (Chaos Mesh, Gremlin)", "Continuous quality metrics tracking (DORA metrics correlation)"],
                "practical_exercises": [{"title": "Enterprise Quality Engineering Architecture Blueprint", "description": "Formulate an enterprise testing strategy defining test coverage thresholds, automated contract verification, and PR quality gates across 40 squads.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Quality Architect directing enterprise automated testing strategy, CI/CD quality gates, and chaos engineering.",
                "assessment_criteria": ["Substantial reduction in production defect escape rates", "Fast CI feedback loops (<10 min test execution via parallelism)", "Organization-wide quality gate adoption"],
                "evidence_of_proficiency": "Enterprise Quality Engineering Framework and Testing Standards Manual.", "hours": 50.0
            }
        }
    },
    "S024": {
        "id": "S024", "name": "CI/CD", "category": "Technical Methods",
        "definition": "Automate build, test and deployment pipelines.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand Continuous Integration and Continuous Deployment principles.", "Create simple GitHub Actions / GitLab CI workflows triggered on push and pull requests.", "Automate code linting and unit test execution in pipeline jobs."],
                "concepts_and_subskills": ["CI/CD fundamentals", "YAML pipeline workflow syntax", "Trigger events (on: push, pull_request)", "Pipeline jobs and sequential steps", "Checking out code and setting up runtime environments"],
                "practical_exercises": [{"title": "Automated Lint & Test CI Workflow", "description": "Write a GitHub Actions workflow that checks out code, installs dependencies, and runs linter and unit tests on every pull request.", "task_type": "ci_workflow"}],
                "expected_performance": "Builds basic automated CI workflows running tests on pull requests under guidance.",
                "assessment_criteria": ["Clean YAML workflow syntax", "Automated failure on failing unit tests", "Fast execution without redundant dependency installations"],
                "evidence_of_proficiency": "GitHub Actions workflow file (.github/workflows/ci.yml) with green checkmark run.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Configure build caching for package managers (npm, pip, maven) to accelerate CI runtimes.", "Manage pipeline secrets securely (GitHub Secrets / GitLab CI variables).", "Build and publish container images to container registries (GHCR / Docker Hub / ECR)."],
                "concepts_and_subskills": ["Dependency caching (actions/cache)", "Secrets management & environment variables", "Building and tagging Docker images in CI", "Registry authentication and push steps", "Multi-job dependency DAGs (needs keyword)"],
                "practical_exercises": [{"title": "Cached Build & Docker Registry Publishing Pipeline", "description": "Create a multi-job pipeline that caches dependencies, runs tests in parallel, builds a Docker image, and pushes to a private container registry.", "task_type": "build_and_publish"}],
                "expected_performance": "Autonomously builds multi-stage CI pipelines with caching and automated container publishing.",
                "assessment_criteria": ["Zero plaintext secrets exposed in pipeline logs", "Dependency caching reducing pipeline runtime by >50%", "Reliable image tagging using commit SHA and release tags"],
                "evidence_of_proficiency": "Tested CI workflow with cached execution and verified container image in registry.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement environment promotion pipelines (Development -> Staging -> Production) with manual approval gates.", "Execute automated zero-downtime deployment strategies (Blue-Green, Rolling updates).", "Automate database migration execution during CD deployment steps."],
                "concepts_and_subskills": ["Environment promotion & protection rules (Required reviewers)", "Blue-Green deployment mechanics", "Automated database migrations (Alembic / Flyway) in CD", "Rollback automation on failed health checks", "Semantic versioning and automated changelog generation"],
                "practical_exercises": [{"title": "Staging to Production CD Pipeline with Approval Gate", "description": "Build an automated CD pipeline deploying to Staging, executing smoke tests, awaiting manual approval, and deploying to Production with automated rollback.", "task_type": "deployment_pipeline"}],
                "expected_performance": "Designs multi-environment continuous delivery pipelines with approval gates and automated rollback.",
                "assessment_criteria": ["Production deployment blocked until explicit reviewer approval", "Automated rollback triggered if smoke test fails", "Safe, transactional database migration execution"],
                "evidence_of_proficiency": "Production CD pipeline configuration with demonstrated rollback capability.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Implement Canary deployments with progressive traffic shifting and automated metric analysis (Argo Rollouts / Flagger).", "Secure software supply chains using cryptographic artifact signing (Cosign) and SBOM generation.", "Manage self-hosted ephemeral CI runner fleets on Kubernetes with autoscaling (Actions Runner Controller - ARC)."],
                "concepts_and_subskills": ["Canary deployments & automated metric analysis (error rate, latency)", "Argo Rollouts / Flagger", "Software Supply Chain Security (SLSA framework, Cosign, Syft)", "Actions Runner Controller (ARC) on Kubernetes", "Matrix builds across multiple OS and runtime versions"],
                "practical_exercises": [{"title": "Argo Rollouts Canary Deployment with Cosign Signing", "description": "Configure an automated pipeline signing artifacts with Cosign, deploying to Kubernetes via Argo Rollouts, and shifting traffic 10% -> 50% -> 100% based on Prometheus metrics.", "task_type": "canary_pipeline"}],
                "expected_performance": "Engineers advanced Canary release pipelines, software supply chain security, and ephemeral CI runner fleets.",
                "assessment_criteria": ["Automated canary abort when error rate exceeds 1%", "Cryptographic signature verification before cluster deployment", "Ephemeral runners scaling dynamically with CI queue depth"],
                "evidence_of_proficiency": "Canary deployment manifests, Cosign verification records, and runner controller configuration.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide CI/CD platform standards, shared reusable workflow libraries, and compliance governance.", "Establish corporate deployment policies enforcing SOC2, HIPAA, and regulatory segregation of duties.", "Optimize enterprise developer productivity metrics (DORA: Deployment Frequency, Lead Time, Change Failure Rate, MTTR)."],
                "concepts_and_subskills": ["Enterprise Reusable Workflow Libraries and Governance", "Regulatory Segregation of Duties (SoD) enforcement in CD", "DORA metrics telemetry and automated tracking", "Enterprise disaster recovery and pipeline resilience"],
                "practical_exercises": [{"title": "Enterprise CI/CD Governance & Reusable Pipeline Standard", "description": "Architect a centralized library of reusable CI/CD workflows enforcing security scans, compliance sign-offs, and automated DORA metric tracking across 80 squads.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal DevOps Architect establishing enterprise CI/CD governance, reusable pipeline platforms, and DORA optimization.",
                "assessment_criteria": ["100% regulatory segregation of duties compliance across all production deployments", "Substantial improvement in DORA deployment frequency and lead time", "Seamless developer adoption of centralized pipeline templates"],
                "evidence_of_proficiency": "Enterprise CI/CD Governance Charter and Centralized Reusable Workflow Repository.", "hours": 45.0
            }
        }
    },
    "S026": {
        "id": "S026", "name": "Monitoring & Observability", "category": "Technical Methods",
        "definition": "Monitor service health, logs, metrics and traces.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the difference between monitoring (known unknowns) and observability (unknown unknowns).", "Collect and view application logs in centralized logging systems (Grafana Loki / CloudWatch).", "Read and interpret basic server metric graphs: CPU, memory, disk, and network I/O."],
                "concepts_and_subskills": ["Monitoring vs Observability concepts", "Centralized log viewing & searching", "System metric dashboards (CPU, RAM, Disk)", "HTTP response status distribution (2xx, 4xx, 5xx)", "Basic threshold alerts"],
                "practical_exercises": [{"title": "Server Health Dashboard Setup", "description": "Configure a Grafana or CloudWatch dashboard visualizing CPU, memory, and HTTP error rates for a web application.", "task_type": "dashboard_setup"}],
                "expected_performance": "Monitors system dashboards, filters logs, and identifies operational anomalies under guidance.",
                "assessment_criteria": ["Accurate dashboard visual representations", "Effective log search queries identifying errors", "Proper alert threshold settings"],
                "evidence_of_proficiency": "Operational monitoring dashboard and sample filtered error log report.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Define and track the Four Golden Signals: Latency, Traffic, Errors, and Saturation.", "Configure structured JSON application logging with contextual metadata (requestId, userId).", "Write PromQL queries and configure alerting rules in Prometheus and Alertmanager."],
                "concepts_and_subskills": ["Four Golden Signals (Google SRE Book)", "Structured JSON logging", "Prometheus metrics collection & scrape configs", "PromQL query syntax (rate, histogram_quantile, sum by)", "Alertmanager notification routing (Slack, PagerDuty)"],
                "practical_exercises": [{"title": "Four Golden Signals Prometheus Dashboard", "description": "Instrument a service with Prometheus client metrics, write PromQL queries calculating 95th percentile latency and error rates, and configure an alert.", "task_type": "promql_dashboard"}],
                "expected_performance": "Autonomously configures Prometheus metrics, writes PromQL queries, and routes alerts to notification channels.",
                "assessment_criteria": ["Correct PromQL rate calculation over appropriate time windows", "Informative alert annotations preventing false alarms", "Structured logs correlating request IDs"],
                "evidence_of_proficiency": "Prometheus alerting configuration and Grafana Golden Signals dashboard.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement distributed tracing across microservices using OpenTelemetry and Jaeger/Tempo.", "Define Service Level Indicators (SLIs), Service Level Objectives (SLOs), and Error Budgets.", "Configure multi-window multi-burn-rate alerts based on Error Budget consumption."],
                "concepts_and_subskills": ["Distributed tracing and span waterfall analysis", "SLI / SLO formulation methodology", "Error Budget tracking and burn rate calculation", "Multi-window multi-burn-rate alerting rules", "Log-trace-metric correlation"],
                "practical_exercises": [{"title": "SLO & Error Budget Burn Rate Alerting Engine", "description": "Formulate a 99.9% availability SLO, deploy a multi-window burn-rate alert in Prometheus, and trace transaction latency across 3 microservices.", "task_type": "slo_implementation"}],
                "expected_performance": "Designs SLO frameworks, tracks error budgets, and correlates traces with metrics during incidents.",
                "assessment_criteria": ["Error budget burn alerts fire accurately without alert fatigue", "End-to-end trace correlation identifying slowest downstream call", "Clear SLO documentation"],
                "evidence_of_proficiency": "SLO specification document and Grafana Error Budget dashboard.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Conduct structured incident post-mortems with blameless root cause analysis (RCA) and actionable action items.", "Design high-cardinality observability pipelines handling millions of metrics/spans cost-effectively.", "Automate synthetic monitoring and end-to-end canary health probing."],
                "concepts_and_subskills": ["Blameless Post-Mortem facilitation and RCA", "High-cardinality metric indexing and cost containment", "Synthetic monitoring & automated user journey probes", "eBPF-based kernel observability (Cilium / Pixie)", "Adaptive alert suppression and deduplication"],
                "practical_exercises": [{"title": "Incident RCA & Synthetic Canary Prober", "description": "Conduct a blameless post-mortem for a simulated outage, author an RCA document, and build an automated synthetic prober testing checkout every 60 seconds.", "task_type": "incident_rca"}],
                "expected_performance": "Leads incident root cause analyses, writes blameless post-mortems, and builds synthetic probing suites.",
                "assessment_criteria": ["Comprehensive RCA identifying systemic vulnerabilities", "Zero-fault blameless facilitation", "Synthetic prober detecting regressions before end users"],
                "evidence_of_proficiency": "Completed Incident Post-Mortem Document and synthetic monitoring prober codebase.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-scale observability platforms across multi-cloud and hybrid environments.", "Establish corporate Site Reliability Engineering (SRE) culture, error budget policies, and executive dashboards.", "Direct FinOps observability governance, eliminating multi-million-dollar telemetry overspending."],
                "concepts_and_subskills": ["Enterprise SRE Platform Architecture", "Corporate Error Budget Policy & Release Gating", "Observability FinOps & Telemetry Volume Governance", "Automated AIOps anomaly detection and self-healing systems"],
                "practical_exercises": [{"title": "Enterprise Observability & SRE Governance Blueprint", "description": "Architect an enterprise observability platform unifying telemetry across 300 microservices, establishing error-budget release gates and reducing tooling spend by 40%.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal SRE Architect setting enterprise observability vision, reliability governance, and SRE operating models.",
                "assessment_criteria": ["Enterprise-wide reliability improvement and MTTR reduction", "Strict error budget policy enforcement gating risky releases", "Substantial cost savings in observability licensing"],
                "evidence_of_proficiency": "Enterprise Observability Strategy Blueprint and SRE Operational Charter.", "hours": 45.0
            }
        }
    },
    "S031": {
        "id": "S031", "name": "Clinical Data Quality", "category": "Technical Methods",
        "definition": "Validate completeness, accuracy and consistency of clinical data.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand dimensions of clinical data quality: completeness, accuracy, consistency, validity, and timeliness.", "Identify missing, duplicate, and out-of-range clinical observations (e.g. impossible vitals or negative lab values).", "Perform basic clinical data validation using SQL or Excel."],
                "concepts_and_subskills": ["Dimensions of Data Quality (DAMA framework in healthcare)", "Physiologically plausible range checks (e.g., blood pressure, heart rate)", "Duplicate encounter and patient record identification", "Basic SQL validation queries", "Data quality issue logging"],
                "practical_exercises": [{"title": "Clinical Lab Range Validation", "description": "Write SQL queries to audit a clinical dataset for missing lab values, invalid negative numbers, and physiological outliers.", "task_type": "data_audit"}],
                "expected_performance": "Audits clinical datasets for basic completeness and physiological range violations under supervision.",
                "assessment_criteria": ["Accurate identification of anomalous lab values", "Zero false positives on valid physiological values", "Structured issue log"],
                "evidence_of_proficiency": "Clinical data audit log and SQL validation scripts.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Implement cross-field clinical consistency rules (e.g. male pregnancy diagnoses, pediatric diagnoses on geriatric patients).", "Validate clinical terminologies against official value sets (ICD-10, CPT, LOINC, RxNorm).", "Build automated clinical data quality dashboards tracking error rates over time."],
                "concepts_and_subskills": ["Cross-field validation rules (Age/Sex vs Diagnosis)", "Terminology value set conformance checking", "Clinical Data Quality scorecards", "Automated anomaly notification workflows", "Root-cause triage of data capture errors"],
                "practical_exercises": [{"title": "Clinical Consistency Rule Engine", "description": "Build an automated validation script testing encounter records for demographic-diagnosis consistency and unmapped local lab codes.", "task_type": "rule_engine"}],
                "expected_performance": "Autonomously writes cross-field clinical validation rules and checks terminology conformance.",
                "assessment_criteria": ["Catches 100% of conflicting demographic-diagnosis pairings", "Identifies unmapped local codes needing standardized mapping", "Clear trend reporting"],
                "evidence_of_proficiency": "Clinical data validation script and automated quality scorecard output.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design automated clinical data validation frameworks for clinical registries and quality reporting (HEDIS, eCQM).", "Conduct reconciliation between EHR clinical documentation, billing claims, and lab feeds.", "Implement automated data profiling pipelines using Great Expectations or dbt tests."],
                "concepts_and_subskills": ["Quality measure data criteria (HEDIS / eCQM validation)", "Clinical vs Claims reconciliation methodologies", "Automated data profiling pipelines", "Validation of longitudinal patient records and duplicate resolution", "Clinical audit sampling techniques"],
                "practical_exercises": [{"title": "HEDIS Quality Measure Validation Pipeline", "description": "Design an automated data validation pipeline verifying patient eligibility, encounter inclusion criteria, and exclusion flags for diabetes quality measures.", "task_type": "hedis_validation"}],
                "expected_performance": "Designs automated validation frameworks ensuring clinical registry and regulatory quality measure integrity.",
                "assessment_criteria": ["Strict adherence to CMS and NCQA quality measure specifications", "Accurate claims-to-EHR reconciliation", "Automated pipeline alerts on data drift"],
                "evidence_of_proficiency": "HEDIS automated validation suite and data reconciliation audit report.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Architect Master Patient Index (MPI) probabilistic matching and deduplication algorithms (Fellegi-Sunter methodology).", "Formulate clinical data quality remediation programs addressing EHR workflow documentation gaps.", "Enforce data quality standards across Health Information Exchanges (HIE) and payer data feeds."],
                "concepts_and_subskills": ["Master Patient Index (MPI) probabilistic matching", "Fellegi-Sunter record linkage theory", "EHR clinical workflow root-cause remediation", "HIE cross-facility data quality governance", "Automated anomaly detection using statistical profiling"],
                "practical_exercises": [{"title": "Master Patient Index Deduplication Engine", "description": "Implement a Python record linkage pipeline matching duplicate clinical patient records using probabilistic weightings across demographics.", "task_type": "mpi_linkage"}],
                "expected_performance": "Engineers Master Patient Index probabilistic matching and leads health system data quality remediation.",
                "assessment_criteria": ["High matching precision (>99%) preventing erroneous patient merges", "Comprehensive audit log of merge/split decisions", "Systemic EHR workflow corrections"],
                "evidence_of_proficiency": "MPI Record Linkage codebase and Clinical Data Quality Remediation Strategy.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise healthcare data governance, clinical data trust frameworks, and regulatory audit compliance.", "Establish health system-wide clinical data quality councils, data stewardship policies, and executive KPIs.", "Direct enterprise clinical AI data readiness and certification for clinical decision support."],
                "concepts_and_subskills": ["Enterprise Clinical Data Governance & Stewardship", "Regulatory compliance (ONC Health IT Certification, HIPAA, CMS mandates)", "Clinical AI data readiness certification", "Executive clinical quality metrics and board reporting"],
                "practical_exercises": [{"title": "Enterprise Clinical Data Quality & Governance Blueprint", "description": "Formulate a health system-wide clinical data quality framework defining data stewardship, MPI governance, and AI-readiness criteria.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Health Data Quality Officer setting enterprise clinical data trust, governance, and regulatory compliance standards.",
                "assessment_criteria": ["Complete compliance with federal health IT quality mandates", "Organization-wide adoption of clinical data stewardship", "High data trust across clinical and analytical stakeholders"],
                "evidence_of_proficiency": "Enterprise Clinical Data Quality Framework and Governance Charter Document.", "hours": 50.0
            }
        }
    },
    "S032": {
        "id": "S032", "name": "Healthcare Interoperability", "category": "Technical Methods",
        "definition": "Enable secure exchange of information across healthcare systems.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand healthcare interoperability fundamentals: syntactic vs semantic interoperability.", "Identify major healthcare data exchange standards (HL7 v2, C-CDA, FHIR).", "Inspect simple HL7 v2 pipe-delimited messages (MSH, PID, PV1, OBR, OBX)."],
                "concepts_and_subskills": ["Interoperability levels (Foundational, Structural, Semantic, Organizational)", "HL7 v2 message anatomy (Segments, Fields, Components)", "C-CDA (Consolidated Clinical Document Architecture) overview", "FHIR overview", "Health Information Exchange (HIE) concepts"],
                "practical_exercises": [{"title": "HL7 v2 Message Inspection & Parsing", "description": "Inspect and parse an ADT^A01 (Admit) message, extracting patient identifier, admission date, and attending physician.", "task_type": "hl7_parsing"}],
                "expected_performance": "Parses and explains basic HL7 v2 and clinical document structures under supervision.",
                "assessment_criteria": ["Accurate field extraction from HL7 segments", "Correct identification of message trigger events", "Understanding of segment delimiter syntax"],
                "evidence_of_proficiency": "HL7 message parsing script with extracted clinical data output.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Configure interface engine communication channels (Mirth Connect / NextGen Connect / Cloverleaf).", "Build transformations converting HL7 v2 messages to JSON or database tables.", "Manage TCP/IP MLLP (Minimal Lower Layer Protocol) network listeners and acknowledge messages (ACK/NACK)."],
                "concepts_and_subskills": ["Interface Engine architecture (Channels, Connectors, Filters, Transformers)", "MLLP (Minimal Lower Layer Protocol) socket communication", "HL7 Acknowledgements (ACK/NACK, AA, AE, AR codes)", "JavaScript / Java transformation scripts in interface engines", "Channel monitoring and queue management"],
                "practical_exercises": [{"title": "Mirth Connect ADT-to-Database Interface Channel", "description": "Build a Mirth Connect channel listening on MLLP, parsing ADT registration messages, and inserting patient encounters into PostgreSQL.", "task_type": "interface_channel"}],
                "expected_performance": "Autonomously builds and configures interface engine channels with MLLP communication and database persistence.",
                "assessment_criteria": ["Reliable MLLP socket connectivity and ACK generation", "Clean data transformation without dropped fields", "Effective channel error queuing"],
                "evidence_of_proficiency": "Exported interface engine channel configuration and verified database ingestion.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Develop FHIR RESTful interfaces bridging legacy HL7 v2 and EHR systems.", "Implement C-CDA document generation and parsing (Continuity of Care Documents - CCD).", "Enforce security standards in healthcare data exchange (TLS 1.3, OAuth2 / SMART on FHIR, mutual authentication)."],
                "concepts_and_subskills": ["HL7 v2 to FHIR resource mapping patterns", "C-CDA XML document parsing and validation", "SMART on FHIR OAuth2 authorization flows", "Secure transport (mTLS / VPN tunnels)", "Interface engine high-availability and queue recovery"],
                "practical_exercises": [{"title": "HL7 v2 to FHIR Patient & Observation Bridge", "description": "Construct an interface bridge transforming incoming HL7 v2 ORU^R01 lab results into standard FHIR Observation and Patient resources.", "task_type": "fhir_bridge"}],
                "expected_performance": "Designs bidirectional bridges translating legacy HL7 v2 feeds to modern FHIR resources.",
                "assessment_criteria": ["Accurate semantic mapping to FHIR core profiles", "Secure authenticated token exchange", "Zero data loss under high message ingestion rates"],
                "evidence_of_proficiency": "Functional interface bridge codebase with test message conversion suites.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Implement federal interoperability mandates: 21st Century Cures Act, TEFCA (Trusted Exchange Framework and Common Agreement).", "Integrate national interoperability networks: Carequality, CommonWell, and Qualified Health Information Networks (QHINs).", "Optimize interface engine throughput, message deduplication, and automated dead-letter reprocessing."],
                "concepts_and_subskills": ["TEFCA and QHIN architecture", "Carequality and CommonWell exchange protocols (IHE XCA, XCPD, XDS.b)", "Federal Information Blocking regulations", "High-throughput interface engine clustering and failover", "Automated reconciliation of cross-network clinical queries"],
                "practical_exercises": [{"title": "TEFCA / IHE Cross-Gateway Query Integration", "description": "Implement an IHE XCPD cross-gateway patient discovery query client connecting to an external HIE test gateway with audit logging.", "task_type": "cross_gateway_exchange"}],
                "expected_performance": "Engineers nationwide health exchange connectivity (TEFCA / Carequality) and ensures information blocking compliance.",
                "assessment_criteria": ["Strict compliance with IHE profile specifications", "Full regulatory alignment with 21st Century Cures Act", "Resilient high-availability interface performance"],
                "evidence_of_proficiency": "Cross-network interoperability client package and compliance audit report.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide health system interoperability ecosystems, API-first clinical integration, and cloud HIEs.", "Establish health system interoperability strategy, vendor negotiation, and regulatory compliance.", "Govern patient data liquidity, cross-enterprise master patient indexes, and payer-provider convergence."],
                "concepts_and_subskills": ["Enterprise Health System Interoperability Architecture", "Payer-Provider Interoperability Mandates (CMS Interoperability Rule)", "National QHIN governance and participation", "Enterprise semantic ontology management across diverse health systems"],
                "practical_exercises": [{"title": "Enterprise Health System Interoperability Blueprint", "description": "Architect a comprehensive interoperability platform unifying 12 hospitals, ambulatory clinics, and payer data feeds under modern FHIR APIs and TEFCA.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Interoperability Officer / Health Informatics Architect setting enterprise data exchange vision and regulatory strategy.",
                "assessment_criteria": ["100% compliance with federal interoperability and information blocking laws", "Seamless real-time clinical data exchange across health systems", "Measurable improvement in patient care coordination and clinician workflow"],
                "evidence_of_proficiency": "Enterprise Healthcare Interoperability Strategy Blueprint and Governance Charter.", "hours": 50.0
            }
        }
    },
    "S034": {
        "id": "S034", "name": "Clinical Workflow Analysis", "category": "Technical Methods",
        "definition": "Analyse clinical processes and translate them into system requirements.",
        "levels": {
            1: {
                "learning_outcomes": ["Observe and document clinical workflows using standard process flowcharts (BPMN / Swimlanes).", "Understand healthcare roles: physicians, nurses, medical assistants, pharmacists, and registration staff.", "Identify obvious clinical workflow bottlenecks and redundant data entry steps."],
                "concepts_and_subskills": ["Clinical workflow observation techniques", "Process mapping and Swimlane diagrams", "Healthcare staffing roles and responsibilities", "Clinical terminology and abbreviations", "Basic ergonomics and clinician time constraints"],
                "practical_exercises": [{"title": "Outpatient Clinic Intake Swimlane Map", "description": "Document an outpatient patient visit from check-in to exam room discharge in a BPMN swimlane diagram, noting redundant questions.", "task_type": "process_map"}],
                "expected_performance": "Maps clinical processes accurately into visual swimlane diagrams under supervision.",
                "assessment_criteria": ["Clear role segregation in swimlane diagram", "Accurate depiction of clinical steps and decision points", "Identification of documentation pain points"],
                "evidence_of_proficiency": "BPMN clinical process flowchart and observation notes.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Conduct structured clinician interviews and shadow observation sessions to elicit system requirements.", "Translate clinical workflows into technical user stories with clear clinical acceptance criteria.", "Perform cognitive load analysis on clinical documentation screens."],
                "concepts_and_subskills": ["Clinician interview techniques", "Clinical user stories & acceptance criteria", "Cognitive load theory in healthcare", "EHR click-count and screen transition analysis", "Patient safety implications of workflow design"],
                "practical_exercises": [{"title": "Medication Reconciliation User Stories & Spec", "description": "Shadow nursing staff during inpatient admission, map medication reconciliation, and author 5 detailed user stories for EHR workflow optimization.", "task_type": "clinical_spec"}],
                "expected_performance": "Autonomously elicits clinical requirements and translates clinician needs into actionable technical specifications.",
                "assessment_criteria": ["User stories reflect real clinical practice and safety requirements", "Measurable reduction in clinician clicks", "Clear acceptance criteria"],
                "evidence_of_proficiency": "Clinical Workflow Analysis Document and prioritized technical requirement backlog.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Design optimized clinical care pathways reducing documentation burden and care gaps.", "Analyze EHR audit logs and interaction data to quantify time spent in EHR by clinical specialty.", "Facilitate multidisciplinary clinical workflow redesign workshops with physicians, nurses, and IT."],
                "concepts_and_subskills": ["Care pathway optimization", "EHR audit log analysis (Time in Notes, Pajama Time)", "Multidisciplinary workshop facilitation", "Clinical decision support workflow integration", "Change management in healthcare (Kotter model)"],
                "practical_exercises": [{"title": "EHR 'Pajama Time' Analysis & Workflow Redesign", "description": "Analyze clinician EHR access timestamps to measure after-hours documentation, and redesign ambulatory clinic workflows to cut documentation time by 25%.", "task_type": "workflow_redesign"}],
                "expected_performance": "Quantifies clinician documentation burden and leads workflow redesign workshops reducing after-hours EHR time.",
                "assessment_criteria": ["Data-driven documentation analysis supported by audit metrics", "Clinician consensus achieved in multidisciplinary sessions", "Proven workflow time savings"],
                "evidence_of_proficiency": "Clinical Workflow Optimization Report with before/after time-motion metrics.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Integrate emerging technologies (ambient voice scribes, CDS algorithms) into complex clinical workflows with minimal friction.", "Conduct Failure Modes and Effects Analysis (FMEA) to proactively identify patient safety hazards in new workflows.", "Design clinical workflow metrics and continuous quality improvement loops."],
                "concepts_and_subskills": ["Ambient clinical intelligence integration", "Healthcare FMEA (Failure Modes and Effects Analysis)", "Patient safety risk assessment", "Continuous Quality Improvement (PDCA / Lean Six Sigma in Healthcare)", "Human Factors Engineering in medicine"],
                "practical_exercises": [{"title": "Ambient AI Scribe Workflow Integration & FMEA", "description": "Design an integrated ambient voice AI workflow for oncology consultations, conducting an FMEA to prevent documentation errors or patient misattribution.", "task_type": "ambient_ai_workflow"}],
                "expected_performance": "Integrates cutting-edge clinical AI tools safely into clinical workflows and executes healthcare FMEAs.",
                "assessment_criteria": ["Proactive mitigation of patient safety risks in FMEA scoring", "Seamless clinician adoption of ambient tools", "Measurable improvement in patient-physician eye contact time"],
                "evidence_of_proficiency": "Healthcare FMEA Risk Analysis Document and Ambient AI Clinical Workflow Blueprint.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise clinical workflow strategy, health system transformation, and clinician well-being initiatives.", "Establish clinical governance councils, medical informatics alignment, and regulatory clinical compliance.", "Lead digital health transformation scaling standardized clinical workflows across multi-hospital health systems."],
                "concepts_and_subskills": ["Enterprise Clinical Transformation Strategy", "Clinician Burnout & Well-Being Governance", "Health System Standardization vs Specialization balance", "Clinical Informatics Executive Leadership"],
                "practical_exercises": [{"title": "Health System Clinical Transformation Blueprint", "description": "Architect a system-wide clinical workflow transformation strategy standardizing care pathways across 10 hospitals and 50 clinics, cutting clinician turnover.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Clinical Informatics Officer setting health system clinical workflow vision, clinician satisfaction, and care efficiency.",
                "assessment_criteria": ["Enterprise-wide clinical workflow standardization achieved", "Measurable reduction in physician and nurse burnout metrics", "High clinical leadership and medical staff endorsement"],
                "evidence_of_proficiency": "Enterprise Clinical Transformation Strategy and Clinician Experience Roadmap.", "hours": 50.0
            }
        }
    },
    "S038": {
        "id": "S038", "name": "Product Analytics", "category": "Technical Methods",
        "definition": "Measure product usage, funnels, retention and feature outcomes.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand core product metrics: DAU, MAU, retention, conversion, and churn.", "Navigate product analytics platforms (Mixpanel, Amplitude, PostHog, Google Analytics 4).", "Build basic event-tracking funnels and conversion charts."],
                "concepts_and_subskills": ["Event-based analytics vs Pageview analytics", "User identity vs Anonymous device tracking", "DAU / MAU ratio (Stickiness)", "Basic Funnel visualization", "Cohort retention curves"],
                "practical_exercises": [{"title": "User Onboarding Funnel Analysis", "description": "Create an onboarding funnel in Amplitude/PostHog tracking Signup -> Email Verify -> Profile Complete -> First Action, identifying drop-off.", "task_type": "funnel_analysis"}],
                "expected_performance": "Builds basic funnels and retention charts in product analytics platforms under guidance.",
                "assessment_criteria": ["Accurate event funnel step definitions", "Clear identification of primary drop-off step", "Proper user segmentation"],
                "evidence_of_proficiency": "Product analytics dashboard and funnel drop-off analysis summary.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Design and maintain a comprehensive Product Tracking Plan (Event Taxonomy and Property Schemas).", "Analyze user retention cohorts (Day 1, Day 7, Day 30) and identify behavioral correlates with retention.", "Calculate customer acquisition cost (CAC), lifetime value (LTV), and churn rates."],
                "concepts_and_subskills": ["Event Tracking Taxonomy (Object-Action naming: e.g. button_clicked vs order_completed)", "Event properties vs User properties", "N-day retention vs Unbounded retention", "LTV / CAC unit economics", "A/B testing variant tracking"],
                "practical_exercises": [{"title": "Product Event Tracking Plan & Retention Cohorts", "description": "Design an event tracking schema for an e-commerce checkout flow, and analyze retention cohorts to identify the 'Aha! moment' feature.", "task_type": "tracking_plan"}],
                "expected_performance": "Autonomously authors event taxonomies and analyzes retention cohorts to find engagement drivers.",
                "assessment_criteria": ["Standardized event naming convention avoiding property duplication", "Accurate cohort retention curve interpretation", "Identification of high-leverage product features"],
                "evidence_of_proficiency": "Product Tracking Plan spreadsheet and Cohort Retention Analysis report.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Build advanced product analytics models: User Paths, Sunburst diagrams, and Feature Adoption curves.", "Implement statistical A/B test analysis in product tools (sample size determination, significance, p-values).", "Model user progression through the product lifecycle (New, Current, Resurrected, Dormant)."],
                "concepts_and_subskills": ["User Journey Mapping / Pathing analysis", "Product Lifecycle cohorts (Quick Ratio: (New + Resurrected) / Churned)", "Statistical A/B test significance (Two-tailed z-tests)", "Feature Adoption and Discovery curves", "Reverse ETL syncing product analytics into CRM (Census / Hightouch)"],
                "practical_exercises": [{"title": "Feature Adoption & A/B Experimentation Analysis", "description": "Analyze an A/B test on a new navigation menu, calculate statistical significance and effect size, and plot the feature adoption curve.", "task_type": "experiment_analysis"}],
                "expected_performance": "Conducts statistical experiment evaluations, user pathing analyses, and lifecycle cohort modeling.",
                "assessment_criteria": ["Accurate determination of statistical significance", "Deep insight into user drop-off via path analysis", "Actionable recommendations for product managers"],
                "evidence_of_proficiency": "Feature Launch Experiment Evaluation Report with statistical analysis and next steps.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Build predictive product models (churn prediction, propensity to buy, lead scoring) using ML.", "Implement unified Customer Data Platform (CDP) pipelines (Segment, RudderStack) with real-time identity stitching.", "Perform multi-touch attribution modeling across marketing and product touchpoints."],
                "concepts_and_subskills": ["Customer Data Platform (CDP) architecture", "Identity stitching (Deterministic vs Probabilistic)", "Multi-touch attribution models (Linear, Time Decay, Shapley Value)", "Predictive churn and propensity modeling in Python/SQL", "Privacy compliance (GDPR consent management in tracking)"],
                "practical_exercises": [{"title": "Identity Stitching & Predictive Churn Pipeline", "description": "Design a SQL pipeline stitching anonymous web sessions to authenticated accounts, and train a logistic regression model predicting 30-day churn.", "task_type": "cdp_and_prediction"}],
                "expected_performance": "Engineers CDP identity stitching, multi-touch attribution, and predictive churn modeling.",
                "assessment_criteria": ["Flawless identity resolution without false merges", "Statistically validated attribution calculations", "Actionable churn risk scoring integrated into operational tools"],
                "evidence_of_proficiency": "Customer identity resolution SQL codebase and churn prediction model evaluation report.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise product intelligence platforms, data governance, and experimentation infrastructure at scale.", "Establish corporate North Star Metric frameworks, input metrics hierarchies, and executive product reviews.", "Govern enterprise product privacy, consent tracking, and global data ethics compliance."],
                "concepts_and_subskills": ["North Star Metric & KPI Tree framework", "Enterprise Experimentation Culture & Governance", "Product Analytics Platform Architecture & Build-vs-Buy", "Global Privacy & Data Ethics Compliance (GDPR, CCPA)"],
                "practical_exercises": [{"title": "Enterprise Product Intelligence & Metric Tree Blueprint", "description": "Formulate the enterprise North Star Metric tree, experimentation governance policy, and CDP data architecture for a multi-product SaaS enterprise.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Product Analytics Architect establishing enterprise product measurement frameworks, experimentation culture, and CDP strategy.",
                "assessment_criteria": ["Clear causal alignment between input metrics and corporate revenue", "Rigorous experimentation governance preventing false discoveries", "Enterprise-wide adoption by executive leadership and product squads"],
                "evidence_of_proficiency": "Enterprise Product Intelligence Strategy Blueprint and Experimentation Policy Manual.", "hours": 45.0
            }
        }
    },
    "S039": {
        "id": "S039", "name": "Requirements Analysis", "category": "Technical Methods",
        "definition": "Elicit, document and validate business and system requirements.",
        "levels": {
            1: {
                "learning_outcomes": ["Participate in stakeholder elicitation meetings and take structured requirement notes.", "Differentiate between functional requirements, non-functional requirements, and business constraints.", "Write simple user stories following the standard format: As a [role], I want [feature], so that [benefit]."],
                "concepts_and_subskills": ["Functional vs Non-Functional Requirements", "User Story format (Role, Feature, Benefit)", "INVEST criteria for user stories", "Stakeholder interview note-taking", "Basic acceptance criteria"],
                "practical_exercises": [{"title": "User Story Backlog Drafting", "description": "Draft 5 well-formed user stories for an e-commerce checkout workflow with clear role, action, and business justification.", "task_type": "user_stories"}],
                "expected_performance": "Writes clear, atomic user stories adhering to INVEST criteria with basic acceptance criteria under guidance.",
                "assessment_criteria": ["Adherence to standard user story syntax", "Clear distinction between functional and non-functional items", "No ambiguity in user benefit"],
                "evidence_of_proficiency": "Documented user story backlog with functional classifications.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Author detailed Acceptance Criteria using the Given-When-Then (Gherkin) BDD format.", "Construct Requirements Traceability Matrices (RTM) linking business goals to system requirements.", "Identify edge cases, error conditions, and non-functional requirements (performance, security, SLA)."],
                "concepts_and_subskills": ["Gherkin BDD format (Given-When-Then)", "Requirements Traceability Matrix (RTM)", "Non-functional requirements specification (NFRs: latency, availability, security)", "Edge case and boundary analysis", "Stakeholder review facilitation"],
                "practical_exercises": [{"title": "BDD Acceptance Criteria & Traceability Matrix", "description": "Create an RTM linking 3 strategic business objectives to 10 user stories with detailed Given-When-Then acceptance scenarios.", "task_type": "rtm_and_bdd"}],
                "expected_performance": "Autonomously writes unambiguous Gherkin acceptance criteria and maintains requirements traceability.",
                "assessment_criteria": ["Given-When-Then scenarios testable and clear", "100% of business goals covered in RTM", "Explicit edge cases and error states specified"],
                "evidence_of_proficiency": "Comprehensive Requirements Traceability Matrix and BDD user story specification.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Perform business process modeling and gap analysis (Current State 'As-Is' vs Future State 'To-Be').", "Decompose complex enterprise features into modular epics, stories, and technical spikes.", "Lead cross-functional requirements refinement sessions resolving conflicting stakeholder priorities."],
                "concepts_and_subskills": ["As-Is vs To-Be process modeling", "Epic decomposition techniques", "Technical spike definitions", "MoSCoW prioritization (Must, Should, Could, Won't)", "Conflict resolution among executive stakeholders"],
                "practical_exercises": [{"title": "Enterprise Feature Epic Decomposition & Gap Analysis", "description": "Document As-Is vs To-Be business processes for an insurance claims workflow, decomposing a massive epic into 12 prioritized user stories.", "task_type": "epic_decomposition"}],
                "expected_performance": "Decomposes complex enterprise domains into actionable roadmaps and mediates stakeholder alignment.",
                "assessment_criteria": ["Clean process gap analysis identifying manual handoff bottlenecks", "Proper vertical slicing of epics into deliverable increments", "Clear MoSCoW prioritization"],
                "evidence_of_proficiency": "Business Process Gap Analysis Document and Epic Decomposition Roadmap.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Author comprehensive Software Requirements Specifications (SRS) conforming to IEEE 830 / ISO 29148 standards.", "Define complex regulatory and compliance requirements (GDPR, HIPAA, SOC2, PCI-DSS) for engineering teams.", "Analyze system boundary interactions, external interface requirements, and data contracts."],
                "concepts_and_subskills": ["IEEE 830 / ISO 29148 SRS standards", "Regulatory compliance requirement engineering", "Data contracts and API interface specifications", "State machine and event-driven requirement modeling", "Formal verification and ambiguity review techniques"],
                "practical_exercises": [{"title": "IEEE Standard Software Requirements Specification (SRS)", "description": "Author a formal 20-page SRS document for a multi-tenant financial reporting system covering security, regulatory auditability, and data retention.", "task_type": "formal_srs"}],
                "expected_performance": "Authors formal, audit-ready Software Requirements Specifications and defines regulatory compliance constraints.",
                "assessment_criteria": ["Complete compliance with IEEE 830 structure", "Zero ambiguous or untestable requirement statements", "Comprehensive regulatory and security coverage"],
                "evidence_of_proficiency": "Formal Software Requirements Specification (SRS) Document.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise product requirements frameworks, Product Management operating models, and backlog governance.", "Establish corporate standards for product discovery, continuous value delivery, and stakeholder alignment.", "Govern strategic roadmaps translating C-suite strategic vision into multi-year technical initiatives."],
                "concepts_and_subskills": ["Enterprise Requirements Governance & Operating Models", "Strategic Product Discovery Frameworks", "C-suite alignment and multi-year initiative roadmapping", "Value Stream Mapping across enterprise organizations"],
                "practical_exercises": [{"title": "Enterprise Product Requirements Framework Blueprint", "description": "Formulate an enterprise-wide requirements governance framework standardizing discovery, BDD adoption, and epic decomposition across 50 squads.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Business Analyst / Chief Product Architect setting enterprise requirements standards, discovery governance, and value delivery models.",
                "assessment_criteria": ["Consistent requirements quality and velocity across all business units", "Elimination of requirement ambiguity and rework downstream", "Tight alignment between corporate strategy and engineering backlogs"],
                "evidence_of_proficiency": "Enterprise Requirements Engineering Framework and Operating Standard Manual.", "hours": 45.0
            }
        }
    },
    "S040": {
        "id": "S040", "name": "Agile Delivery", "category": "Technical Methods",
        "definition": "Plan and deliver work using agile practices.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand Agile values and principles (Agile Manifesto) and the Scrum framework.", "Participate actively in standard ceremonies: Daily Standup, Sprint Planning, Review, and Retrospective.", "Estimate task effort using story points (Planning Poker / Fibonacci sequence)."],
                "concepts_and_subskills": ["Agile Manifesto (4 values, 12 principles)", "Scrum roles: Product Owner, Scrum Master, Developers", "Sprint ceremonies (Planning, Daily Scrum, Review, Retro)", "Story pointing and Fibonacci estimation", "Sprint Backlog and Kanban boards"],
                "practical_exercises": [{"title": "Sprint Ceremony Participation & Pointing", "description": "Participate in a simulated sprint planning session, estimate stories using Fibonacci pointing, and formulate daily standup updates.", "task_type": "scrum_simulation"}],
                "expected_performance": "Participates effectively in Scrum ceremonies, understands agile roles, and estimates stories accurately.",
                "assessment_criteria": ["Clear understanding of Scrum ceremony objectives", "Consistent story point estimation", "Active participation in retrospectives"],
                "evidence_of_proficiency": "Sprint planning estimation log and retrospective action item contributions.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Track sprint progress and team capacity using Burn-Down charts and Velocity metrics.", "Apply Kanban principles: visualize workflow, limit Work-in-Progress (WIP), and optimize flow.", "Define and enforce Definition of Ready (DoR) and Definition of Done (DoD)."],
                "concepts_and_subskills": ["Sprint Burn-Down & Burn-Up charts", "Team Velocity & Capacity planning", "Kanban WIP (Work-in-Progress) limits", "Definition of Ready (DoR) and Definition of Done (DoD)", "Jira / Linear board configuration"],
                "practical_exercises": [{"title": "Kanban Board Setup with WIP Limits & DoD", "description": "Configure an agile board with customized workflow columns, WIP limits on 'In Progress' tasks, and an explicit Definition of Done checklist.", "task_type": "kanban_setup"}],
                "expected_performance": "Autonomously configures agile boards, tracks velocity, enforces WIP limits, and maintains Definition of Done.",
                "assessment_criteria": ["Effective WIP limits preventing multitasking bottlenecks", "Reliable velocity calculations over multiple sprints", "Strict DoD enforcement before story completion"],
                "evidence_of_proficiency": "Configured Agile board with documented DoR/DoD standards and velocity report.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Facilitate Scrum ceremonies as a Scrum Master or Agile Coach, removing blockers and team impediments.", "Conduct effective sprint retrospectives using structured frameworks (Start-Stop-Continue, Sailboat, 4Ls).", "Coach engineering teams on technical agility: CI/CD integration, pair programming, and continuous refinement."],
                "concepts_and_subskills": ["Servant Leadership & Impediment removal", "Retrospective facilitation techniques (Sailboat, 4Ls, Fishbone)", "Continuous backlog refinement techniques", "Cycle Time & Lead Time flow metrics (Cumulative Flow Diagrams)", "Coaching team psychological safety"],
                "practical_exercises": [{"title": "Retrospective Facilitation & Blocker Remediation", "description": "Facilitate a structured team retrospective on a challenging release, identify systemic bottlenecks, and track 3 measurable improvement experiments.", "task_type": "retro_facilitation"}],
                "expected_performance": "Facilitates impactful agile ceremonies, resolves team delivery blockers, and optimizes flow metrics.",
                "assessment_criteria": ["High engagement and constructive action items in retrospectives", "Measurable reduction in team Cycle Time", "Effective cross-team dependency resolution"],
                "evidence_of_proficiency": "Facilitated retrospective outcome document with tracked action items and CFD chart.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Scale agile practices across multiple squads using frameworks (SAFe, LeSS, Spotify Model, Scrum@Scale).", "Coordinate Program Increment (PI) Planning and manage cross-squad dependency maps.", "Optimize value stream flow using Cumulative Flow Diagrams and Monte Carlo forecasting."],
                "concepts_and_subskills": ["Scaled Agile Frameworks (SAFe, LeSS, Scrum@Scale)", "Program Increment (PI) Planning & Release Trains (ARTs)", "Cross-team dependency management and risk ROAMing", "Monte Carlo delivery forecasting", "Value Stream Mapping in software delivery"],
                "practical_exercises": [{"title": "Scaled PI Planning & Dependency Matrix", "description": "Coordinate a multi-squad PI planning session across 4 teams, resolve cross-team blockers in a program board, and ROAM program risks.", "task_type": "scaled_planning"}],
                "expected_performance": "Coordinates scaled agile planning across multi-squad release trains and manages cross-team dependencies.",
                "assessment_criteria": ["Flawless resolution of cross-squad dependency blockers", "Predictable PI commitment delivery", "Accurate Monte Carlo delivery forecasts"],
                "evidence_of_proficiency": "Scaled Agile Program Board, Dependency Matrix, and PI Objectives Document.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise agile delivery operating models, portfolio governance, and Lean-Agile transformation.", "Establish corporate agility metrics correlating DORA delivery speed with business outcomes.", "Lead cultural transformation shifting traditional command-and-control organizations to autonomous product teams."],
                "concepts_and_subskills": ["Enterprise Lean-Agile Transformation Strategy", "Lean Portfolio Management (LPM) and dynamic funding", "Autonomous Squad Organization Design (Team Topologies)", "Executive coaching and organizational change management"],
                "practical_exercises": [{"title": "Enterprise Agile Operating Model & LPM Blueprint", "description": "Architect an enterprise-wide Lean-Agile operating model implementing Lean Portfolio Management and Team Topologies across a 500-person division.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Enterprise Agile Transformation Leader setting corporate delivery models, Lean Portfolio Management, and organizational agility.",
                "assessment_criteria": ["Successful transition to autonomous, stream-aligned product teams", "Significant reduction in time-to-market for enterprise initiatives", "Sustainable Lean-Agile cultural adoption at all leadership levels"],
                "evidence_of_proficiency": "Enterprise Agile Operating Model Blueprint and Lean Portfolio Governance Charter.", "hours": 45.0
            }
        }
    },
    "S041": {
        "id": "S041", "name": "Project Planning", "category": "Technical Methods",
        "definition": "Define scope, schedules, dependencies and delivery plans.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the Project Management Triple Constraint: Scope, Time, and Cost.", "Decompose project deliverables into a Work Breakdown Structure (WBS).", "Create basic Gantt chart schedules and track milestones in project tools (MS Project, Asana, Monday.com)."],
                "concepts_and_subskills": ["Triple Constraint (Iron Triangle)", "Work Breakdown Structure (WBS dictionary)", "Milestones and deliverables definition", "Basic Gantt charts and task linking (Finish-to-Start)", "Task duration estimation"],
                "practical_exercises": [{"title": "Software Release Work Breakdown Structure", "description": "Construct a 3-level WBS for a software feature release, define milestones, and schedule tasks in a Gantt chart.", "task_type": "wbs_planning"}],
                "expected_performance": "Builds clear Work Breakdown Structures and Gantt chart schedules under supervision.",
                "assessment_criteria": ["Hierarchical WBS covering 100% of defined scope (100% rule)", "Logical Finish-to-Start dependencies without orphan tasks", "Clear, measurable milestone criteria"],
                "evidence_of_proficiency": "Documented Work Breakdown Structure and Gantt chart schedule.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Identify the Critical Path using the Critical Path Method (CPM) and calculate total float / slack time.", "Maintain a project Risk Register with risk probability, impact scoring, and mitigation plans.", "Track resource allocations and identify resource overallocation bottlenecks."],
                "concepts_and_subskills": ["Critical Path Method (CPM: Early Start, Early Finish, Late Start, Late Finish)", "Total Float vs Free Float calculation", "Risk Register (Probability x Impact matrix, mitigation strategies)", "Resource loading and resource leveling", "Project Charter creation"],
                "practical_exercises": [{"title": "Critical Path Calculation & Risk Register", "description": "Calculate early/late dates and critical path across a 15-task network diagram, and build a risk register with 5 prioritized risks and mitigations.", "task_type": "critical_path_calc"}],
                "expected_performance": "Autonomously calculates critical paths, levels resource allocations, and maintains risk registers.",
                "assessment_criteria": ["Accurate critical path determination", "Comprehensive risk scoring with actionable mitigation owners", "Balanced resource allocation without overallocation"],
                "evidence_of_proficiency": "Network logic diagram with CPM calculations and active Project Risk Register.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Track financial and schedule performance using Earned Value Management (EVM: PV, EV, AC, CPI, SPI).", "Manage formal project change control: change requests, impact analysis, and change control board (CCB) reviews.", "Develop comprehensive stakeholder communication plans and RACI matrices."],
                "concepts_and_subskills": ["Earned Value Management (EVM: CV, SV, CPI, SPI, EAC, ETC)", "Change Control Process (Change Request forms, CCB approvals)", "RACI Matrix (Responsible, Accountable, Consulted, Informed)", "Stakeholder engagement plans", "Procurement and vendor statement of work (SOW) basics"],
                "practical_exercises": [{"title": "Earned Value Analysis & Change Request Package", "description": "Calculate CPI and SPI for an inflight project experiencing scope additions, evaluate variance, and draft a formal Change Request package for the CCB.", "task_type": "evm_and_change"}],
                "expected_performance": "Monitors projects using Earned Value Management, conducts change impact assessments, and manages RACI matrices.",
                "assessment_criteria": ["Accurate mathematical EVM calculations", "Rigorous change impact analysis on budget and critical path", "Clear RACI governance eliminating role confusion"],
                "evidence_of_proficiency": "EVM Performance Report and approved Project Change Request Package.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Perform quantitative risk analysis using Monte Carlo schedule and budget simulations.", "Manage complex multi-project resource dependencies and program-level critical chains (CCPM).", "Lead vendor negotiations, contract delivery milestones, and Service Level Agreement (SLA) enforcement."],
                "concepts_and_subskills": ["Monte Carlo simulation for schedule confidence (P50, P80, P90)", "Critical Chain Project Management (CCPM / buffer management)", "Vendor contract management (Fixed price vs T&M, penalty clauses)", "Program-level milestone synchronization", "Executive steering committee governance"],
                "practical_exercises": [{"title": "Monte Carlo Schedule Confidence & Vendor SLA Audit", "description": "Run a Monte Carlo schedule simulation to establish an 85% confidence delivery date, and audit vendor deliverables against contractual SLA milestones.", "task_type": "monte_carlo_schedule"}],
                "expected_performance": "Performs quantitative risk simulations, manages multi-vendor delivery contracts, and presents to executive committees.",
                "assessment_criteria": ["Statistically robust Monte Carlo schedule distribution", "Enforceable contractual SLA milestone criteria", "Effective C-suite executive status reporting"],
                "evidence_of_proficiency": "Quantitative Schedule Risk Analysis Report and Executive Project Governance Pack.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Project Management Office (PMO) governance, portfolio roadmaps, and capital allocation frameworks.", "Establish corporate standards combining predictive (PMP/Waterfall) and adaptive (Agile/Scrum) hybrid delivery.", "Direct strategic organizational initiatives with multi-million-dollar capital budgets and board accountability."],
                "concepts_and_subskills": ["Enterprise PMO Architecture and Governance", "Hybrid Delivery Frameworks (WBS + Agile Execution)", "Capital Budgeting and Strategic Portfolio Prioritization", "Board-level program accountability and value realization"],
                "practical_exercises": [{"title": "Enterprise PMO Governance & Hybrid Framework Blueprint", "description": "Architect an enterprise PMO governance framework managing a $50M project portfolio, integrating hybrid delivery roadmaps and executive gate reviews.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Project Officer / Head of PMO setting enterprise project governance, capital portfolio allocation, and executive delivery standards.",
                "assessment_criteria": ["Enterprise-wide alignment between capital investment and strategic execution", "Predictable project delivery with <5% budget variance across portfolio", "Executive board endorsement and governance adoption"],
                "evidence_of_proficiency": "Enterprise PMO Governance Framework and Strategic Portfolio Management Charter.", "hours": 45.0
            }
        }
    },
    "S042": {
        "id": "S042", "name": "API Integration", "category": "Technical Methods",
        "definition": "Integrate systems through APIs and data contracts.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand API integration fundamentals: endpoints, request headers, authentication tokens, and payloads.", "Make test API requests using API clients (Postman, Insomnia, curl).", "Parse JSON responses and handle standard HTTP success and error responses."],
                "concepts_and_subskills": ["API Request anatomy (URL, Method, Headers, Body)", "Postman / Insomnia collections and environment variables", "API Keys and Bearer Token headers", "JSON parsing and error status handling", "Reading vendor API documentation"],
                "practical_exercises": [{"title": "Postman API Integration Test Collection", "description": "Create a Postman collection querying a third-party weather API, saving auth tokens into environment variables, and testing status codes.", "task_type": "postman_collection"}],
                "expected_performance": "Interacts with external APIs using tools like Postman and parses response payloads under supervision.",
                "assessment_criteria": ["Clean Postman collection organization", "Correct environment variable scoping for API keys", "Accurate response data inspection"],
                "evidence_of_proficiency": "Exported Postman collection with passing automated test assertions.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Consume REST APIs programmatically using backend HTTP clients (requests in Python, Axios in Node.js).", "Implement OAuth2 client credential flows and token refresh workflows.", "Handle incoming webhooks securely with signature verification (HMAC SHA-256)."],
                "concepts_and_subskills": ["HTTP client libraries (requests / httpx / axios)", "OAuth2 Client Credentials grant flow", "Token expiration and automated refresh", "Webhook consumption and HMAC signature verification", "Connection timeouts and retry handling"],
                "practical_exercises": [{"title": "Stripe Webhook Consumer with HMAC Verification", "description": "Write a backend service that listens for Stripe payment webhooks, verifies the cryptographic signature header, and updates order status.", "task_type": "webhook_consumer"}],
                "expected_performance": "Autonomously builds programmatic API consumers with OAuth2 authentication and verifies incoming webhook signatures.",
                "assessment_criteria": ["Flawless HMAC signature verification rejecting spoofed requests", "Automatic OAuth2 token refresh on expiration", "Clean error logging on HTTP timeouts"],
                "evidence_of_proficiency": "Tested API consumer service codebase with mock webhook verification tests.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement resilient integration patterns: Exponential Backoff, Jitter, and Circuit Breakers (Tenacity / Polly).", "Handle asynchronous API rate limits with Token Bucket throttling and request queuing.", "Transform complex third-party data models into internal domain schemas using data contracts."],
                "concepts_and_subskills": ["Exponential Backoff with jitter algorithms", "Circuit Breaker pattern (Closed, Open, Half-Open states)", "Rate limit handling (429 Retry-After header parsing)", "Data mapping and transformation layers", "Idempotency handling across partner APIs"],
                "practical_exercises": [{"title": "Resilient Partner Integration with Circuit Breaker", "description": "Build an integration client communicating with a flaky partner API, implementing exponential backoff retries, circuit breaker state tracking, and fallback caches.", "task_type": "resilient_client"}],
                "expected_performance": "Engineers resilient third-party API clients with circuit breakers, retries, and strict data contract mapping.",
                "assessment_criteria": ["Circuit breaker opens on repeated downstream failures preventing thread starvation", "Exponential backoff retries preventing server hammering", "Deterministic domain model mapping"],
                "evidence_of_proficiency": "Resilient API client package with unit tests simulating downstream failure and recovery.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Architect high-volume event-driven API integrations using asynchronous message brokers (Kafka, RabbitMQ, SQS).", "Implement bidirectional batch and real-time synchronization pipelines with conflict resolution (Last-Write-Wins / Vector Clocks).", "Enforce contract testing using Pact to detect partner API schema drift before production deployment."],
                "concepts_and_subskills": ["Event-driven integration topologies", "Bidirectional synchronization and conflict resolution", "Pact Contract Testing for external integrations", "mTLS (Mutual TLS) enterprise authentication", "Large payload streaming and multipart uploads"],
                "practical_exercises": [{"title": "Bidirectional CRM Sync Engine with Pact Testing", "description": "Build an event-driven synchronization service reconciling customer data between Salesforce and internal databases, with Pact contract tests detecting schema drift.", "task_type": "sync_engine"}],
                "expected_performance": "Architects event-driven bidirectional system integrations, resolves synchronization conflicts, and validates contracts.",
                "assessment_criteria": ["Zero data loss or infinite synchronization loops", "Automated contract testing alerting on partner schema changes", "Secure mTLS communication across enterprise boundaries"],
                "evidence_of_proficiency": "Bidirectional integration service repository with Pact contract test results.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise integration architecture (EAI), Enterprise Service Bus (ESB) modernization, and iPaaS strategy (MuleSoft, Boomi).", "Establish corporate API integration governance, partner onboarding portals, and SLA enforcement.", "Direct enterprise digital ecosystem integration across ERP, CRM, banking, and supply chain partners."],
                "concepts_and_subskills": ["Enterprise Application Integration (EAI) architecture", "iPaaS platform evaluation and governance", "Partner integration developer portals and sandbox environments", "Zero-trust B2B integration security architecture"],
                "practical_exercises": [{"title": "Enterprise B2B Integration & Partner Portal Blueprint", "description": "Architect a centralized B2B partner integration platform connecting 200 external logistics and banking partners with self-service sandboxes and SLA monitoring.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Integration Architect directing enterprise integration platforms, partner ecosystems, and iPaaS governance.",
                "assessment_criteria": ["Scalable platform supporting millions of daily partner API calls", "Self-service partner onboarding cutting integration time from weeks to hours", "Complete security and regulatory audit sign-off"],
                "evidence_of_proficiency": "Enterprise Integration Architecture Blueprint and Partner API Governance Policy.", "hours": 45.0
            }
        }
    },
    "S043": {
        "id": "S043", "name": "Data Governance", "category": "Technical Methods",
        "definition": "Define ownership, quality, lineage and access controls for data.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand data governance pillars: Data Quality, Data Lineage, Metadata Management, and Data Security.", "Tag and classify data according to sensitivity levels (Public, Internal, Confidential, Restricted).", "Document data assets in a business glossary or data catalog."],
                "concepts_and_subskills": ["Data Governance definition and objectives", "Data Classification tiers (Public, Confidential, PII)", "Business Glossary vs Data Dictionary", "Data ownership roles (Data Owners, Data Stewards)", "Basic metadata tagging"],
                "practical_exercises": [{"title": "Business Glossary & Data Asset Cataloging", "description": "Catalog 20 enterprise data attributes in a data catalog, defining business definitions, data owners, and sensitivity classifications.", "task_type": "cataloging_task"}],
                "expected_performance": "Catalogs data assets, defines business glossary terms, and applies sensitivity classification tags under supervision.",
                "assessment_criteria": ["Unambiguous business definitions avoiding technical jargon", "Accurate sensitivity classification", "Clear data owner assignment"],
                "evidence_of_proficiency": "Documented Business Glossary and Data Classification matrix.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Establish automated data cataloging using metadata platforms (Alation, Collibra, Apache Atlas).", "Trace end-to-end data lineage from source systems through transformations to BI dashboards.", "Define Role-Based Access Control (RBAC) policies restricting access to confidential and PII data."],
                "concepts_and_subskills": ["Automated Data Catalogs (Collibra / Alation / DataHub)", "End-to-End Data Lineage mapping", "Role-Based Access Control (RBAC) policies", "Data stewardship workflows and issue remediation", "Data retention policy schedules"],
                "practical_exercises": [{"title": "Data Lineage Map & RBAC Access Policy", "description": "Map column-level data lineage for a financial metric from operational tables to executive reports, and formulate RBAC access policies.", "task_type": "lineage_mapping"}],
                "expected_performance": "Autonomously maps data lineage, establishes data cataloging workflows, and defines RBAC access policies.",
                "assessment_criteria": ["Unbroken column-level lineage graph from source to report", "Strict RBAC rules restricting access to sensitive columns", "Clear data steward review workflow"],
                "evidence_of_proficiency": "Documented Data Lineage Diagram and RBAC Access Control Policy Document.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Enforce regulatory compliance frameworks: GDPR (Right to be Forgotten, DSAR), CCPA, and BCBS 239.", "Implement automated Data Quality SLAs and monitoring rules across data pipelines.", "Design Data Anonymization, Pseudonymization, and Tokenization schemes for analytical environments."],
                "concepts_and_subskills": ["Regulatory compliance (GDPR, CCPA, BCBS 239)", "Data Subject Access Requests (DSAR) automation", "Data masking, pseudonymization, and tokenization", "Data Quality Service Level Agreements (SLAs)", "Data privacy impact assessments (DPIA)"],
                "practical_exercises": [{"title": "GDPR Compliance Pipeline & Pseudonymization Engine", "description": "Implement a pipeline executing automated DSAR data deletion across database tables and pseudonymizing PII in analytical replicas.", "task_type": "gdpr_compliance"}],
                "expected_performance": "Designs automated GDPR/CCPA compliance pipelines, pseudonymization schemes, and data quality SLAs.",
                "assessment_criteria": ["100% complete and verifiable DSAR record deletion", "Irreversible pseudonymization protecting patient/customer identity", "Clear SLA violation alerting"],
                "evidence_of_proficiency": "GDPR Automated Compliance Pipeline code and Data Quality SLA Agreement.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Implement modern Data Contracts enforcing schema, semantic, and quality guarantees between producer and consumer squads.", "Automate data lineage capture using OpenLineage and integrate with Marquez / DataHub.", "Establish automated policy-as-code data access governance across cloud data warehouses (Immuta / Privacera)."],
                "concepts_and_subskills": ["Data Contracts specification and CI enforcement", "OpenLineage standard and automated lineage emission", "Policy-as-Code data access governance (Immuta, Privacera)", "Data Mesh federated computational governance", "Cross-border data transfer compliance"],
                "practical_exercises": [{"title": "Data Contract Enforcement with OpenLineage", "description": "Define a YAML Data Contract for an orders dataset, enforce breaking change checks in CI, and capture OpenLineage metadata in DataHub.", "task_type": "data_contracts"}],
                "expected_performance": "Engineers automated Data Contracts, OpenLineage metadata pipelines, and policy-as-code data governance.",
                "assessment_criteria": ["Data contract CI gate blocking schema regressions", "Real-time automated OpenLineage graph updates", "Attribute-based access control (ABAC) dynamically masking sensitive fields"],
                "evidence_of_proficiency": "Data Contract specification repository and OpenLineage integration configuration.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide Data Governance frameworks, Data Mesh federated governance, and Chief Data Office strategy.", "Establish corporate data ethics policies, AI training data governance, and regulatory board accountability.", "Direct multi-million-dollar data risk remediation programs across global enterprise jurisdictions."],
                "concepts_and_subskills": ["Chief Data Officer (CDO) Strategic Operating Model", "Federated Computational Governance in Data Mesh", "AI Ethics and Generative AI training data governance", "Global regulatory compliance strategy (BCBS 239, HIPAA, GDPR)"],
                "practical_exercises": [{"title": "Enterprise Data Governance & Data Mesh Strategy Blueprint", "description": "Architect an enterprise Data Governance operating model for a global financial institution, establishing federated domain stewardship and AI data ethics.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Chief Data Officer / Principal Data Governance Architect setting corporate data trust, ethics, and global compliance standards.",
                "assessment_criteria": ["Enterprise-wide adoption of federated data governance", "Full regulatory audit clearance with zero data compliance fines", "C-suite and board endorsement of corporate data strategy"],
                "evidence_of_proficiency": "Enterprise Data Governance Strategy Blueprint and Corporate Data Ethics Charter.", "hours": 45.0
            }
        }
    },
    "S050": {
        "id": "S050", "name": "SOAP Web Services", "category": "Technical Methods",
        "definition": "Build and consume SOAP/WSDL service interfaces.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand SOAP protocol fundamentals: XML envelopes, headers, bodies, and faults.", "Read and interpret Web Services Description Language (WSDL) contract files.", "Test existing SOAP web services using SoapUI / Postman."],
                "concepts_and_subskills": ["SOAP envelope, header, and body structure", "WSDL anatomy (types, message, portType, binding, service)", "SOAP Faults and error handling", "Testing SOAP endpoints in SoapUI", "XML Schema Definition (XSD) basics"],
                "practical_exercises": [{"title": "SoapUI Service Test Project", "description": "Load a public currency exchange WSDL into SoapUI, craft a valid XML request envelope, and inspect the SOAP response and faults.", "task_type": "soapui_test"}],
                "expected_performance": "Inspects WSDL contracts and crafts valid SOAP XML requests in SoapUI under supervision.",
                "assessment_criteria": ["Well-formed XML adhering to schema", "Accurate SoapUI endpoint invocation", "Understanding of SOAP Fault structures"],
                "evidence_of_proficiency": "SoapUI test project file and saved SOAP XML request/response transcripts.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Generate Java/Python client code from WSDL contracts using wsimport or zeep.", "Consume SOAP web services programmatically with parameter serialization.", "Handle XML namespaces and parse complex nested response schemas."],
                "concepts_and_subskills": ["Client code generation (wsimport, cxf-codegen, zeep)", "XML Namespaces and prefix handling", "SOAP request serialization and response deserialization", "HTTP basic authentication in SOAP headers", "SOAP logging and debugging"],
                "practical_exercises": [{"title": "Programmatic Python/Java SOAP Client", "description": "Generate a client from an enterprise customer lookup WSDL and invoke service operations programmatically with error handling.", "task_type": "soap_client"}],
                "expected_performance": "Autonomously generates client bindings from WSDLs and consumes SOAP web services in code.",
                "assessment_criteria": ["Clean code generation without schema compilation errors", "Proper XML namespace handling", "Robust handling of SOAP Fault exceptions"],
                "evidence_of_proficiency": "Working Java/Python SOAP client application with passing unit tests.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement server-side SOAP services using JAX-WS, Apache CXF, or Spring Web Services.", "Enforce WS-Security (WSS) standards: UsernameToken, XML Signature, and XML Encryption.", "Design custom XML schemas (XSD) and contract-first WSDL services."],
                "concepts_and_subskills": ["JAX-WS / Apache CXF server implementation", "Contract-First vs Code-First web service development", "WS-Security (UsernameToken, Digital Signatures, Encryption)", "WSDL binding protocols (SOAP 1.1 vs SOAP 1.2)", "MTOM (Message Transmission Optimization Mechanism) for binary attachments"],
                "practical_exercises": [{"title": "Contract-First SOAP Service with WS-Security", "description": "Author an XSD and WSDL contract for a banking ledger service, generate Java server code with Apache CXF, and enforce WS-Security UsernameToken authentication.", "task_type": "secure_soap_service"}],
                "expected_performance": "Develops contract-first SOAP web services and secures endpoints using WS-Security standards.",
                "assessment_criteria": ["Strict adherence to WSDL contract-first design", "Verified WS-Security authentication rejecting unsigned requests", "Proper MTOM binary attachment handling"],
                "evidence_of_proficiency": "Secured Apache CXF / JAX-WS server repository with integration test suite.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Optimize high-throughput XML parsing and serialization using StAX (Streaming API for XML) instead of heavy DOM trees.", "Build API Gateway translation layers converting legacy SOAP services into modern REST / JSON APIs.", "Diagnose performance bottlenecks: XML payload size, schema validation overhead, and network latency."],
                "concepts_and_subskills": ["StAX streaming XML parsing vs DOM/SAX", "SOAP to REST mediation in API Gateways (Kong, Apigee)", "Schema validation performance tuning", "XML threat protection (XXE - XML External Entity injection prevention)", "Mutual TLS (mTLS) for legacy B2B web services"],
                "practical_exercises": [{"title": "SOAP-to-REST API Gateway Facade & XXE Hardening", "description": "Configure an API Gateway facade translating a legacy SOAP backend into modern REST/JSON endpoints, securing against XXE vulnerabilities.", "task_type": "soap_facade"}],
                "expected_performance": "Optimizes XML parsing throughput, secures against XXE attacks, and builds modern REST facades over SOAP.",
                "assessment_criteria": ["Measurable reduction in XML parsing latency using streaming parsers", "Zero XXE injection vulnerabilities", "Seamless REST-to-SOAP translation in gateway"],
                "evidence_of_proficiency": "API Gateway translation policy configuration and XXE security test report.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise legacy integration modernization roadmaps decommissioning SOAP in favor of REST / gRPC.", "Govern enterprise B2B partner integration standards, legacy contract lifecycles, and technical debt reduction.", "Ensure business continuity and regulatory compliance during large-scale enterprise service cutovers."],
                "concepts_and_subskills": ["Enterprise SOA Modernization Strategy", "Decommissioning legacy SOAP/WSDL infrastructure", "Strangler Fig migration pattern for enterprise services", "B2B partner migration management and SLA compliance"],
                "practical_exercises": [{"title": "Enterprise SOA Modernization & SOAP Retirement Blueprint", "description": "Formulate a migration strategy retiring 150 legacy SOAP web services in a financial institution, transitioning to cloud-native REST/gRPC microservices.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Enterprise Integration Architect directing SOA modernization, SOAP retirement, and B2B migration strategy.",
                "assessment_criteria": ["Seamless migration of enterprise partners with zero transactional disruption", "Complete elimination of legacy XML security vulnerabilities", "Significant reduction in infrastructure licensing and maintenance costs"],
                "evidence_of_proficiency": "Enterprise SOA Modernization Strategy and SOAP Decommissioning Blueprint.", "hours": 45.0
            }
        }
    },
    "S062": {
        "id": "S062", "name": "Cloud Cost Management (FinOps)", "category": "Technical Methods",
        "definition": "Measure, allocate and optimise cloud spend using FinOps practices.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand cloud billing fundamentals: On-Demand pricing, data transfer costs, and compute/storage billing metrics.", "Navigate cloud billing consoles (AWS Cost Explorer, Azure Cost Management, GCP Billing).", "Identify obvious cloud resource waste: unattached EBS volumes, idle test instances, and uncompressed storage."],
                "concepts_and_subskills": ["Cloud pricing models (On-Demand, Reserved, Spot)", "AWS Cost Explorer / Cost and Usage Report (CUR)", "Cloud cost drivers (Compute, Storage, Egress data transfer)", "Identifying unattached volumes & idle resources", "Setting basic budget alerts"],
                "practical_exercises": [{"title": "Cloud Waste Audit & Budget Alerting", "description": "Analyze cloud billing reports, identify 3 unattached storage volumes and stopped instances, and configure an automated monthly budget threshold alert.", "task_type": "finops_audit"}],
                "expected_performance": "Navigates cloud billing tools, identifies idle resource waste, and sets budget alerts under supervision.",
                "assessment_criteria": ["Accurate identification of unattached cloud resources", "Correct budget alert threshold configuration", "Understanding of data transfer cost implications"],
                "evidence_of_proficiency": "Cloud Cost Waste Audit Report with identified immediate savings.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Establish automated cost allocation tagging policies (Environment, Owner, CostCenter, Application).", "Analyze compute purchasing options: Reserved Instances (RIs) vs Savings Plans (Compute vs EC2 Instance).", "Generate monthly team cost allocation reports demonstrating showback."],
                "concepts_and_subskills": ["Cost Allocation Tagging strategies", "Reserved Instances (RIs) vs Savings Plans mechanics", "Showback vs Chargeback concepts", "Rightsizing compute instances based on CPU/RAM metrics", "S3 Storage Class optimization (Standard vs Glacier)"],
                "practical_exercises": [{"title": "Tagging Enforcement & Savings Plan Analysis", "description": "Implement a cloud tagging policy across resources, calculate optimal Savings Plan commitment based on historical baseline compute, and build a team showback report.", "task_type": "finops_showback"}],
                "expected_performance": "Autonomously enforces tagging policies, calculates Savings Plans commitments, and builds showback reports.",
                "assessment_criteria": ["Consistent tag coverage across >95% of active resources", "Accurate Savings Plan commitment calculation maximizing break-even ROI", "Clear team showback reporting"],
                "evidence_of_proficiency": "Cloud Tagging Governance Policy and Savings Plan ROI Analysis Document.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Implement FinOps lifecycle phases: Inform, Optimize, Operate across engineering teams.", "Automate idle resource shutdown and rightsizing using Infrastructure as Code (Terraform) and serverless automation.", "Establish Unit Economics tracking: cost per active user, cost per API request, or cost per transaction."],
                "concepts_and_subskills": ["FinOps Foundation Framework (Inform, Optimize, Operate)", "Unit Economics modeling (Cost per transaction / user)", "Automated rightsizing & scheduling (AWS Instance Scheduler)", "Architectural cost optimization (Serverless, Graviton ARM processors)", "Spot instance integration for fault-tolerant batch workloads"],
                "practical_exercises": [{"title": "Unit Economics Model & Automated Scheduler", "description": "Model cloud cost per completed customer transaction, and deploy an automated Lambda scheduler shutting down non-production environments on weekends, saving 28%.", "task_type": "unit_economics"}],
                "expected_performance": "Establishes FinOps unit economics models, automates environment scheduling, and drives team optimization.",
                "assessment_criteria": ["Accurate unit cost attribution tied to business metrics", "Measurable cost reduction through automated scheduling", "Engineering team engagement with FinOps practices"],
                "evidence_of_proficiency": "Unit Economics Financial Model and automated scheduler Terraform repository.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Implement automated cloud anomaly detection and real-time cost spike alerting.", "Design advanced multi-cloud and container cost allocation architectures (Kubecost, OpenCost).", "Manage cloud commitments portfolio: blended Savings Plans, convertible RIs, and marketplace resale."],
                "concepts_and_subskills": ["Automated cost anomaly detection (AWS Cost Anomaly Detection / Machine Learning)", "Containerized cost allocation (Kubecost / OpenCost per namespace/pod)", "Commitment portfolio management and risk hedging", "Cloud contract negotiation (EDP - Enterprise Discount Program)", "FinOps KPI tracking (effective savings rate, coverage rate)"],
                "practical_exercises": [{"title": "Kubernetes Namespace Cost Allocation with Kubecost", "description": "Deploy Kubecost in a shared multi-tenant Kubernetes cluster, allocate compute and memory costs down to engineering squads, and configure real-time Slack spike alerts.", "task_type": "kubecost_allocation"}],
                "expected_performance": "Engineers containerized cost allocation via Kubecost, manages commitments portfolios, and detects anomalies.",
                "assessment_criteria": ["Granular pod-level cost attribution in shared clusters", "Zero undetected billing anomalies", "High commitment coverage (>80%) with minimal risk of over-commitment"],
                "evidence_of_proficiency": "Kubecost deployment configuration and Container Cost Allocation Dashboard.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise FinOps strategy, cloud financial engineering operating models, and corporate chargeback.", "Lead executive cloud contract negotiations (AWS EDP, Azure Enterprise Agreement) securing multi-million-dollar discounts.", "Govern organization-wide cloud unit economics, capital expenditure alignment, and board-level financial reporting."],
                "concepts_and_subskills": ["Enterprise FinOps Operating Model & Culture", "Executive cloud vendor contract negotiations (AWS EDP / Azure EA)", "Full Chargeback automation into corporate ERP (SAP / NetSuite)", "Cloud Unit Economics integration with corporate P&L and gross margin"],
                "practical_exercises": [{"title": "Enterprise FinOps Transformation Blueprint", "description": "Architect an enterprise FinOps framework for an enterprise spending $30M annually in cloud, establishing automated chargeback, EDP discount strategy, and gross margin optimization.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal FinOps Architect / Cloud Financial Engineering Director directing enterprise cloud financial strategy and executive vendor negotiations.",
                "assessment_criteria": ["Millions in audited annualized cloud savings", "Full alignment of cloud expenditure with corporate gross margins", "C-suite and board endorsement of FinOps operating governance"],
                "evidence_of_proficiency": "Enterprise FinOps Strategy Blueprint and Cloud Financial Governance Manual.", "hours": 45.0
            }
        }
    }
}

