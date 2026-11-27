# Role Skill Framework (RSF): Skill-to-Skill Relationship Matrix

**Document Version:** 1.0.0  
**Target Scope:** All 65 Canonical Skills (S001–S065)  
**Relationship Types:** Prerequisite, Part-Of, Related-To, Used-With, Alternative-To, Builds-On, Supersedes  
**Governance:** Strict Directionality, DAG Cycle Prohibition, No Cross-Skill Proficiency Inference.

---

## 1. Architectural Principles & Semantics

Each relationship between canonical skills is defined with strict semantic directionality, reflexivity rules, and validation constraints:

| Relationship Type | Directionality | Symmetry | Semantic Definition | Cycle Enforcement | Progression Impact |
| :--- | :---: | :---: | :--- | :---: | :--- |
| **`prerequisite`** | Directed ($A \to B$) | Asymmetric | Skill $A$ must be acquired to foundational level before commencing learning of Skill $B$. | **STRICT DAG** (No direct or transitive cycles) | Blocks progression to $B$ until $A$ is validated. |
| **`part-of`** | Directed ($A \to B$) | Asymmetric | Skill $A$ is a specialized sub-domain, constituent component, or specification of larger Skill $B$. | **STRICT DAG** (No cycles) | Recommends learning $A$ during or after $B$. |
| **`builds-on`** | Directed ($A \to B$) | Asymmetric | Skill $B$ represents an advanced architectural or contextual specialization extending foundational Skill $A$. | **STRICT DAG** (No cycles) | Sequences $B$ after $A$ in advanced milestones. |
| **`supersedes`** | Directed ($A \to B$) | Asymmetric | Skill $A$ is the modern industry standard that replaces or renders legacy Skill $B$ obsolete. | **STRICT DAG** (No cycles) | Flags $B$ for retirement; recommends transition to $A$. |
| **`related-to`** | Non-Directed ($A \leftrightarrow B$) | Symmetric | Shared conceptual or domain affinity, but neither requires the other. | Symmetric / Bidirectional | Suggested complementary learning. |
| **`used-with`** | Non-Directed ($A \leftrightarrow B$) | Symmetric | Frequently co-occurring in production stacks, tooling pipelines, or architecture. | Symmetric / Bidirectional | High-affinity bundle recommendation. |
| **`alternative-to`** | Non-Directed ($A \leftrightarrow B$) | Symmetric | Functional or technological substitutes serving the same core architectural purpose. | Symmetric / Bidirectional | Informs technology migration or alternative paths. |

> [!IMPORTANT]
> **Strict Non-Inference Rule (Requirement 14):**
> Under NO circumstances does validated proficiency in Skill $A$ infer or grant proficiency in Skill $B$, regardless of relationship type (even for `part-of`, `used-with`, or `alternative-to`). Each skill requires independent, evidence-backed evaluation.

---

## 2. Master Skill Relationship Catalog (S001–S065)

The table below establishes the baseline relationship graph connecting the 65 canonical skills across all 7 relationship types:

| Source ID | Source Skill Name | Relationship Type | Target ID | Target Skill Name | Evidence / Rationale | Conf. | Status |
| :---: | :--- | :---: | :---: | :--- | :--- | :---: | :---: |
| **S001** | SQL | `prerequisite` | **S007** | Data Modelling | Relational algebra and schema querying are foundational to designing logical/physical data models. | 0.98 | Approved |
| **S001** | SQL | `prerequisite` | **S008** | ETL Processes | Extract, transform, and load pipelines require core SQL data manipulation fluency. | 0.95 | Approved |
| **S001** | SQL | `used-with` | **S002** | Python | Standard enterprise analytical and engineering pairing across data extraction and analysis pipelines. | 0.99 | Approved |
| **S001** | SQL | `used-with` | **S037** | Cloud Data Warehousing | Snowflake/BigQuery query execution directly relies on ANSI SQL dialects. | 0.98 | Approved |
| **S002** | Python | `prerequisite` | **S035** | Machine Learning | Python numerical libraries (numpy, scikit-learn) are prerequisite to predictive modeling. | 0.98 | Approved |
| **S002** | Python | `used-with` | **S036** | Apache Spark | PySpark distributed pipeline execution pairs Python runtime with Spark JVM clusters. | 0.95 | Approved |
| **S002** | Python | `supersedes` | **S053** | Python 2 | Python 3 reached mandatory enterprise standard after Python 2 official EOL in 2020. | 1.00 | Approved |
| **S003** | Microsoft Excel | `alternative-to` | **S004** | Power BI | Excel desktop workbooks serve as baseline analysis alternatives to interactive Power BI dashboards. | 0.88 | Approved |
| **S003** | Microsoft Excel | `alternative-to` | **S005** | Tableau | Excel pivot and chart reporting provides entry-level alternative to Tableau visual analytics. | 0.85 | Approved |
| **S004** | Power BI | `alternative-to` | **S005** | Tableau | Direct enterprise market substitutes for visual business intelligence and executive reporting. | 0.95 | Approved |
| **S004** | Power BI | `used-with` | **S001** | SQL | Power BI DirectQuery and import modes connect directly to SQL tabular data sources. | 0.92 | Approved |
| **S006** | Statistical Analysis | `prerequisite` | **S035** | Machine Learning | Probability distributions, regression, and hypothesis testing are prerequisite to ML algorithms. | 0.96 | Approved |
| **S006** | Statistical Analysis | `prerequisite` | **S010** | Credit Risk Analysis | Quantitative risk scoring and probability of default rely directly on statistical methods. | 0.92 | Approved |
| **S007** | Data Modelling | `prerequisite` | **S037** | Cloud Data Warehousing | Star schema and 3NF relational design are required prior to warehouse architecture setup. | 0.94 | Approved |
| **S007** | Data Modelling | `used-with` | **S058** | dbt (data build tool) | Modular dbt staging and marts layers implement formal dimensional data models. | 0.93 | Approved |
| **S008** | ETL Processes | `part-of` | **S043** | Data Governance | Data lineage and ingestion pipeline auditing form a core operational pillar of data governance. | 0.85 | Approved |
| **S008** | ETL Processes | `alternative-to` | **S052** | Informatica PowerCenter | Informatica PowerCenter represents legacy on-premises ETL platform alternative. | 0.90 | Approved |
| **S009** | Generative AI for Analytics | `builds-on` | **S035** | Machine Learning | GenAI LLM prompt workflows build upon classical ML representations and feature spaces. | 0.90 | Approved |
| **S009** | Generative AI for Analytics | `used-with` | **S059** | RAG Applications | Enterprise analytical assistants use RAG pipelines over vector embeddings. | 0.94 | Approved |
| **S010** | Credit Risk Analysis | `related-to` | **S011** | AML Transaction Monitoring | Shared financial compliance and counterparty behavioral risk domains. | 0.88 | Approved |
| **S010** | Credit Risk Analysis | `builds-on` | **S012** | Regulatory Reporting | Risk analysis outputs directly generate Basel/EBA capital adequacy regulatory submissions. | 0.89 | Approved |
| **S011** | AML Transaction Monitoring | `used-with` | **S063** | ISO 20022 Payment Data | Real-time AML detection parses structured ISO 20022 pain/pacs payment message streams. | 0.92 | Approved |
| **S012** | Regulatory Reporting | `supersedes` | **S057** | LIBOR Rate Reporting | Modern risk and regulatory reporting supersedes deprecated LIBOR rates with ARR/SOFR benchmarks. | 1.00 | Approved |
| **S013** | Java | `used-with` | **S018** | REST API Design | Spring Boot / Jakarta EE backends implement standard enterprise REST endpoints. | 0.94 | Approved |
| **S013** | Java | `used-with` | **S036** | Apache Spark | Spark core engine runs on the JVM, sharing direct Java bytecode compatibility. | 0.91 | Approved |
| **S014** | JavaScript | `prerequisite` | **S015** | TypeScript | TypeScript is a strict typed superset of JavaScript; JS syntax and runtime are strictly prerequisite. | 1.00 | Approved |
| **S014** | JavaScript | `prerequisite` | **S016** | React | React component lifecycles and JSX require core JavaScript ES6+ language fluency. | 0.98 | Approved |
| **S014** | JavaScript | `prerequisite` | **S017** | Node.js | Server-side Node.js event loops and asynchronous execution rely directly on JavaScript runtime. | 0.98 | Approved |
| **S014** | JavaScript | `supersedes` | **S049** | jQuery | Modern ES6+ DOM APIs and framework ecosystems supersede legacy jQuery utility scripts. | 0.95 | Approved |
| **S015** | TypeScript | `used-with` | **S016** | React | Enterprise frontends standardize on TypeScript typed React component definitions. | 0.96 | Approved |
| **S015** | TypeScript | `used-with` | **S017** | Node.js | Production backend services use TypeScript compiler over Node.js runtime engines. | 0.95 | Approved |
| **S016** | React | `supersedes` | **S054** | AngularJS (1.x) | Component-based reactive frameworks supersede legacy two-way-binding AngularJS 1.x architectures. | 0.98 | Approved |
| **S018** | REST API Design | `alternative-to` | **S050** | SOAP Web Services | Lightweight REST JSON contracts represent modern alternatives to heavyweight XML SOAP WSDLs. | 0.95 | Approved |
| **S018** | REST API Design | `used-with` | **S042** | API Integration | API design contracts define the schemas consumed by multi-system integrations. | 0.92 | Approved |
| **S019** | Automated Testing | `part-of` | **S024** | CI/CD | Unit, integration, and end-to-end test execution gates automated deployment pipelines. | 0.96 | Approved |
| **S020** | Git | `prerequisite` | **S024** | CI/CD | Version control triggers, webhooks, and trunk-based merges are prerequisite to CI/CD pipelines. | 0.98 | Approved |
| **S021** | Docker | `prerequisite` | **S022** | Kubernetes | Containerization primitives (images, cgroups, runtimes) are strictly prerequisite to K8s orchestration. | 0.99 | Approved |
| **S021** | Docker | `used-with` | **S024** | CI/CD | Multi-stage Docker image builds occur inside automated CI build runners. | 0.95 | Approved |
| **S022** | Kubernetes | `used-with` | **S023** | AWS Cloud Services | Production container workloads deploy to Amazon EKS managed Kubernetes clusters. | 0.94 | Approved |
| **S023** | AWS Cloud Services | `builds-on` | **S062** | Cloud Cost Mgmt (FinOps) | FinOps cost governance architectures monitor, tag, and optimize AWS cloud resource spend. | 0.92 | Approved |
| **S024** | CI/CD | `alternative-to` | **S051** | Puppet Config Mgmt | Immutable CI/CD container deployments supersede/substitute mutable host configuration management. | 0.86 | Approved |
| **S025** | Linux Administration | `prerequisite` | **S021** | Docker | Linux kernel namespaces, cgroups, file permissions, and shell scripting are prerequisite to containers. | 0.95 | Approved |
| **S026** | Monitoring & Observability | `used-with` | **S061** | OpenTelemetry | OpenTelemetry instrumentation agents provide distributed traces and metrics to monitoring backends. | 0.96 | Approved |
| **S027** | HL7 FHIR | `prerequisite` | **S032** | Healthcare Interoperability | FHIR REST resources and JSON/XML models are foundational to modern health data exchange. | 0.96 | Approved |
| **S027** | HL7 FHIR | `used-with` | **S028** | EHR Platforms | Modern EHR systems (Epic, Cerner) expose FHIR APIs for third-party clinical integration. | 0.94 | Approved |
| **S028** | EHR Platforms | `used-with` | **S034** | Clinical Workflow Analysis | Workflow analysis directly evaluates provider documentation and ordering paths inside EHR screens. | 0.91 | Approved |
| **S029** | Clinical Data Standards | `supersedes` | **S056** | ICD-9-CM Coding | Modern clinical data terminology (ICD-10-CM, SNOMED, LOINC) supersedes deprecated ICD-9. | 1.00 | Approved |
| **S029** | Clinical Data Standards | `used-with` | **S031** | Clinical Data Quality | Vocabulary conformance and terminology validation directly enforce clinical data quality. | 0.93 | Approved |
| **S030** | Healthcare Data Privacy | `related-to` | **S044** | Info Security Fundamentals | HIPAA/HITECH healthcare privacy guidelines extend baseline enterprise information security. | 0.92 | Approved |
| **S033** | Revenue Cycle Management | `used-with` | **S028** | EHR Platforms | Charge capture and medical billing modules interface with EHR clinical documentation. | 0.90 | Approved |
| **S035** | Machine Learning | `builds-on` | **S064** | AI Model Risk Management | Model risk governance (SR 11-7, EU AI Act) evaluates bias, drift, and explainability of ML pipelines. | 0.93 | Approved |
| **S036** | Apache Spark | `supersedes` | **S055** | Hadoop MapReduce | In-memory Spark RDD/DataFrame processing completely supersedes high-latency disk-based MapReduce. | 1.00 | Approved |
| **S036** | Apache Spark | `used-with` | **S060** | Data Lakehouse Formats | Spark clusters write and read optimized Apache Iceberg and Delta Lake ACID transaction logs. | 0.95 | Approved |
| **S037** | Cloud Data Warehousing | `used-with` | **S058** | dbt (data build tool) | Modern data stack pushes transformation jobs into Snowflake/BigQuery via dbt SQL models. | 0.96 | Approved |
| **S038** | Product Analytics | `related-to` | **S039** | Requirements Analysis | Quantitative user telemetry and cohort retention metrics directly inform feature requirements. | 0.88 | Approved |
| **S039** | Requirements Analysis | `prerequisite` | **S040** | Agile Delivery | Well-refined user stories and acceptance criteria are prerequisite to sprint backlog execution. | 0.92 | Approved |
| **S040** | Agile Delivery | `used-with` | **S041** | Project Planning | Scrum/Kanban sprint delivery synchronizes with milestone tracking and resource planning. | 0.93 | Approved |
| **S043** | Data Governance | `builds-on` | **S064** | AI Model Risk Management | AI data quality, lineage, and feature store accountability build directly on enterprise data governance. | 0.91 | Approved |
| **S045** | SAS (Base / EG) | `alternative-to` | **S002** | Python | Traditional SAS statistical computing packages serve as legacy alternatives to open-source Python. | 0.90 | Approved |
| **S046** | Excel VBA Macros | `alternative-to` | **S002** | Python | Legacy desktop Excel automation via VBA serves as predecessor/alternative to Python scripts. | 0.88 | Approved |
| **S047** | QlikView | `alternative-to` | **S004** | Power BI | Legacy in-memory QlikView associative dashboards represent older alternative to Power BI. | 0.89 | Approved |
| **S048** | Crystal Reports | `supersedes` | **S004** | Power BI | Interactive Power BI enterprise semantic models supersede pixel-perfect Crystal Reports. | 0.91 | Approved |
| **S058** | dbt (data build tool) | `used-with` | **S060** | Data Lakehouse Formats | dbt models materialize incremental tables directly on top of Delta Lake / Iceberg formats. | 0.92 | Approved |
| **S059** | RAG Applications | `builds-on` | **S065** | AI Clinical Doc Review | Clinical documentation review leverages RAG workflows over clinical knowledge bases. | 0.89 | Approved |

---

## 3. Dedicated Legacy Replacement Analysis (5 Archived Skills)

The reference workbook explicitly archives 5 skills that have been superseded by modern standards. The matrix defines the direct modernization paths:

```
[S053] Python 2                ==== superseded by ====>  [S002] Python (Python 3.x)
[S054] AngularJS (1.x)         ==== superseded by ====>  [S016] React & [S015] TypeScript
[S055] Hadoop MapReduce        ==== superseded by ====>  [S036] Apache Spark & [S060] Lakehouse Formats
[S056] ICD-9-CM Coding         ==== superseded by ====>  [S029] Clinical Data Standards & [S027] HL7 FHIR
[S057] LIBOR Rate Reporting    ==== superseded by ====>  [S012] Regulatory Reporting & [S063] ISO 20022
```

---

## 4. Directed Acyclic Graph (DAG) Integrity & Cycle Prevention

To guarantee reliable execution of learning pathways:
1. All subgraphs spanned by `{prerequisite, builds-on, supersedes, part-of}` must satisfy DAG constraints:
   $$\forall \text{ paths } v_1, v_2, \dots, v_k \text{ with } (v_i, v_{i+1}) \in E_{\text{directed}}, \quad v_1 \neq v_k$$
2. Cycle detection algorithm (Tarjan's or Depth-First Search with recursion stack tracking) must execute **prior** to committing any relationship insertion or modification.
3. Attempting to add a relationship that introduces a directed cycle must be rejected immediately with an HTTP 400 Bad Request error detailing the exact cycle path (e.g., `S014 -> S015 -> S016 -> S014`).
