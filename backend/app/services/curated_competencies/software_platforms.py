"""Curated competency definitions for Software & Platforms (S004, S005, S023, S028, S037, S047, S048, S052)."""

from typing import Any

SOFTWARE_PLATFORMS_SKILLS: dict[str, dict[str, Any]] = {
    "S004": {
        "id": "S004",
        "name": "Power BI",
        "category": "Software & Platforms",
        "definition": "Build data models, reports and interactive dashboards.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Connect Power BI Desktop to Excel, CSV, and relational database sources.",
                    "Build standard visuals (bar charts, line charts, cards, tables, matrices).",
                    "Format visual properties, titles, colors, and apply basic slicers.",
                ],
                "concepts_and_subskills": [
                    "Power BI Desktop interface",
                    "Data ingestion (Excel, CSV, SQL)",
                    "Visual types (Bar, Line, Pie, Card, Matrix)",
                    "Canvas formatting and visual interactions",
                    "Basic slicers and date filtering",
                ],
                "practical_exercises": [
                    {
                        "title": "Executive Sales KPI Dashboard",
                        "description": "Import monthly sales data into Power BI Desktop, build card KPIs for Revenue and Margin, and add category slicers.",
                        "task_type": "bi_report",
                    }
                ],
                "expected_performance": "Builds clear single-page Power BI reports connected to flat files with standard visualizations.",
                "assessment_criteria": [
                    "Accurate visual summarization matching source totals",
                    "Professional report formatting and contrast",
                    "Responsive slicer filtering",
                ],
                "evidence_of_proficiency": "Power BI Desktop report file (.pbix) with verified KPI visuals.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Perform data cleansing and transformations in Power Query Editor (M language).",
                    "Build star schema relational data models with 1-to-many single-direction relationships.",
                    "Write basic DAX calculated columns and explicit measures (SUM, AVERAGE, DIVIDE).",
                ],
                "concepts_and_subskills": [
                    "Power Query transformation steps",
                    "Star schema modeling (Fact and Dimension tables)",
                    "Relationship cardinality & cross-filter direction",
                    "Basic DAX explicit measures vs implicit measures",
                    "DIVIDE function with safe divide-by-zero handling",
                ],
                "practical_exercises": [
                    {
                        "title": "Star Schema Financial Report",
                        "description": "Model fact and dimension tables, establish single-direction relationships, and author DAX measures for Profit Margin %.",
                        "task_type": "data_model_report",
                    }
                ],
                "expected_performance": "Autonomously cleans data in Power Query, designs star schemas, and writes explicit DAX measures.",
                "assessment_criteria": [
                    "Clean dimensional model without bi-directional relationship ambiguity",
                    "Exclusive use of explicit DAX measures instead of implicit aggregations",
                    "Accurate mathematical calculations",
                ],
                "evidence_of_proficiency": "Validated .pbix model with star schema and DAX measures table.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Author advanced DAX expressions using CALCULATE, FILTER, ALL, and time-intelligence (YTD, Prior Year).",
                    "Implement Row-Level Security (RLS) with dynamic role filters (USERPRINCIPALNAME).",
                    "Publish reports to Power BI Service, configure workspaces, scheduled refresh, and apps.",
                ],
                "concepts_and_subskills": [
                    "DAX context transition (Filter context vs Row context)",
                    "CALCULATE, ALL, ALLEXCEPT, REMOVEFILTERS",
                    "Time intelligence functions (SAMEPERIODLASTYEAR, TOTALYTD, DATESBETWEEN)",
                    "Dynamic Row-Level Security (RLS)",
                    "Power BI Service workspaces, On-premises Data Gateway, Scheduled refresh",
                ],
                "practical_exercises": [
                    {
                        "title": "Time-Intelligence & Dynamic RLS Dashboard",
                        "description": "Construct an enterprise revenue model with Year-over-Year growth measures and dynamic RLS restricting regional managers to their assigned territories.",
                        "task_type": "advanced_bi_project",
                    }
                ],
                "expected_performance": "Designs complex DAX time intelligence, enforces dynamic security, and manages cloud publishing.",
                "assessment_criteria": [
                    "Flawless Year-over-Year DAX calculation across leap years and missing dates",
                    "Verified RLS security test simulating multiple user roles",
                    "Reliable scheduled data refresh via Gateway",
                ],
                "evidence_of_proficiency": "Published Power BI Service App with dynamic RLS and automated refresh schedules.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Diagnose report latency using Performance Analyzer and optimize DAX queries with DAX Studio.",
                    "Implement composite models combining DirectQuery, Import mode, and Aggregation tables.",
                    "Deploy automated CI/CD deployment pipelines using Power BI Deployment Pipelines and ALM Toolkit.",
                ],
                "concepts_and_subskills": [
                    "DAX Studio query plan and Server Timings analysis (Formula Engine vs Storage Engine / VertiPaq)",
                    "Composite models & Dual storage mode",
                    "VertiPaq engine optimization (cardinality reduction, column encoding)",
                    "ALM Toolkit schema comparisons and deployment pipelines",
                    "Incremental refresh policy configuration",
                ],
                "practical_exercises": [
                    {
                        "title": "Large-Scale VertiPaq Model Performance Tuning",
                        "description": "Optimize a slow 100-million row report in DAX Studio, eliminating high-cardinality columns and configuring user-defined aggregations to achieve <1s visual render time.",
                        "task_type": "bi_performance_tuning",
                    }
                ],
                "expected_performance": "Tunes heavy semantic models, diagnoses VertiPaq bottlenecks, and automates deployment pipelines.",
                "assessment_criteria": [
                    "Documented >5x speedup in DAX query evaluation time",
                    "Storage size reduction through cardinality optimization",
                    "Seamless CI/CD deployment without report corruption",
                ],
                "evidence_of_proficiency": "DAX Studio Server Timings benchmark report and optimized enterprise semantic model.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise Power BI / Microsoft Fabric tenant governance, capacity planning, and security architecture.",
                    "Establish organization-wide semantic layer standards, certified dataset certification, and self-service governance.",
                    "Govern Power BI REST APIs, automated tenant audit logging, and disaster recovery.",
                ],
                "concepts_and_subskills": [
                    "Microsoft Fabric / Power BI Premium capacity management",
                    "Tenant settings, admin audit logs, and data loss prevention (DLP) policies",
                    "Enterprise certified semantic model architecture",
                    "Power BI REST API automation and PowerShell governance scripts",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise BI Tenant Governance & Capacity Blueprint",
                        "description": "Design an enterprise Power BI tenant architecture with centralized certified semantic models, Premium capacity autoscaling, and automated audit monitoring.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal Enterprise BI Architect setting organization-wide Fabric/Power BI governance, security, and capacity standards.",
                "assessment_criteria": [
                    "Comprehensive tenant security and data governance compliance",
                    "Cost-effective capacity sizing preventing throttling",
                    "Scalable self-service BI adoption strategy",
                ],
                "evidence_of_proficiency": "Enterprise BI Architecture Strategy and Governance Specification Document.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S005": {
        "id": "S005",
        "name": "Tableau",
        "category": "Software & Platforms",
        "definition": "Create analytical visualisations and dashboards.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Connect Tableau Desktop to spreadsheets and database tables.",
                    "Understand dimensions vs measures, discrete (blue) vs continuous (green) fields.",
                    "Build fundamental chart types (bar charts, line charts, scatter plots, geographic maps).",
                ],
                "concepts_and_subskills": [
                    "Tableau Desktop interface and data pane",
                    "Dimensions vs Measures",
                    "Discrete vs Continuous fields",
                    "Show Me visual selection",
                    "Basic Marks card (Color, Size, Label, Tooltip)",
                ],
                "practical_exercises": [
                    {
                        "title": "Regional Sales Geographic Visualization",
                        "description": "Connect to sales orders, create a geographic map showing sales by state with color-coded profit ratios and tooltips.",
                        "task_type": "tableau_workbook",
                    }
                ],
                "expected_performance": "Builds clean single-sheet Tableau visualizations with appropriate field types and tooltips.",
                "assessment_criteria": [
                    "Correct distinction between dimensions and measures",
                    "Accurate map plotting and visual encoding",
                    "Informative and formatted tooltips",
                ],
                "evidence_of_proficiency": "Tableau packaged workbook (.twbx) with interactive map and trend charts.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Assemble interactive multi-sheet dashboards with dashboard actions (Filter, Highlight, URL).",
                    "Author calculated fields (basic math, string manipulation, date logic).",
                    "Create parameters for dynamic dimension and measure switching.",
                ],
                "concepts_and_subskills": [
                    "Dashboard layouts (Tiled vs Floating containers)",
                    "Dashboard Filter and Highlight actions",
                    "Basic Calculated Fields (ZN, DATEDIFF, DATEADD, IF-THEN)",
                    "Parameters and parameter controls",
                    "Sets and Combined Sets",
                ],
                "practical_exercises": [
                    {
                        "title": "Executive KPI Dashboard with Dynamic Parameter",
                        "description": "Construct an executive dashboard with interactive filter actions and a parameter allowing users to toggle between Revenue and Units sold.",
                        "task_type": "interactive_dashboard",
                    }
                ],
                "expected_performance": "Autonomously builds multi-view interactive dashboards with filter actions and parameters.",
                "assessment_criteria": [
                    "Intuitive dashboard container layout across screen resolutions",
                    "Seamless cross-filtering without performance lag",
                    "Accurate parameter calculation logic",
                ],
                "evidence_of_proficiency": "Interactive Tableau dashboard published to Tableau Server / Cloud or Tableau Public.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Write Level of Detail (LOD) expressions (FIXED, INCLUDE, EXCLUDE) to control aggregation granularity.",
                    "Implement Table Calculations (Running Total, Moving Average, Percent of Total, Window functions).",
                    "Design published data sources (.tdsx) and configure incremental extracts.",
                ],
                "concepts_and_subskills": [
                    "LOD Expressions (FIXED, INCLUDE, EXCLUDE)",
                    "Table Calculations and Compute Using partitioning",
                    "Order of Operations in Tableau (Extract -> Data Source -> Context -> Dimension -> Measure -> Table Calc)",
                    "Tableau Data Extracts (Hyper) & refresh schedules",
                    "Context Filters for LOD scoping",
                ],
                "practical_exercises": [
                    {
                        "title": "Customer Lifetime Value & Cohort LOD Analysis",
                        "description": "Build an analytical report using {FIXED [Customer ID] : MIN([Order Date])} to calculate customer cohorts and repeat purchase rates.",
                        "task_type": "lod_analytics",
                    }
                ],
                "expected_performance": "Designs complex LOD calculations, table calculations, and manages published Hyper extracts.",
                "assessment_criteria": [
                    "Deep mastery of Tableau's Order of Operations",
                    "Accurate LOD calculation matching SQL benchmark",
                    "Proper table calculation direction and addressing",
                ],
                "evidence_of_proficiency": "Advanced analytical workbook utilizing FIXED LODs and moving averages.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Diagnose workbook latency using Tableau Performance Recording and optimize Hyper extracts.",
                    "Build complex visual analytics (custom Sankey diagrams, radial charts, dynamic zone visibility).",
                    "Configure security: User Filters, row-level security (ISMEMBEROF, USERNAME), and Tableau Server permissions.",
                ],
                "concepts_and_subskills": [
                    "Tableau Performance Recorder analysis",
                    "Hyper engine query optimization & extract tuning",
                    "Dynamic Zone Visibility and container management",
                    "Row-level security with data source filters",
                    "Tableau Prep Conductor automated data flows",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Dashboard Optimization & RLS Deployment",
                        "description": "Profile a slow dashboard with Performance Recorder, eliminate unnecessary calculations, optimize extract filters, and implement secure Row-Level Security.",
                        "task_type": "performance_and_security",
                    }
                ],
                "expected_performance": "Optimizes dashboard rendering performance, designs custom advanced charts, and enforces enterprise security.",
                "assessment_criteria": [
                    "Demonstrated >50% reduction in initial dashboard render time",
                    "Bulletproof row-level security verified across multiple user accounts",
                    "Clean Prep workflow feeding Hyper extract",
                ],
                "evidence_of_proficiency": "Performance recording audit log and secured enterprise dashboard.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise Tableau Server / Cloud deployments, multi-site topologies, and cluster sizing.",
                    "Govern organization-wide visual analytics standards, data certification, and metadata catalogs.",
                    "Automate server administration using Tableau REST API, metadata API (GraphQL), and TSC (Tableau Server Client).",
                ],
                "concepts_and_subskills": [
                    "Tableau Server architecture (Backgrounder, VizQL, Application Server scaling)",
                    "Enterprise governance (Certified Data Sources, Data Lineage)",
                    "Tableau REST API and Python TSC automation",
                    "Disaster recovery and backup (tsm maintenance backup)",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Visual Analytics Governance & REST Automation",
                        "description": "Develop automated Python scripts using Tableau REST API to audit user permissions, monitor backgrounder job queues, and certify enterprise data sources.",
                        "task_type": "enterprise_architecture",
                    }
                ],
                "expected_performance": "Principal Visual Analytics Architect governing enterprise Tableau Server/Cloud infrastructure and automation.",
                "assessment_criteria": [
                    "High-availability server topology and backgrounder queue stability",
                    "Automated permission and usage auditing scripts",
                    "Organization-wide visual governance adoption",
                ],
                "evidence_of_proficiency": "Enterprise Tableau Governance Strategy Document and Automation Script Repository.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S023": {
        "id": "S023",
        "name": "AWS Cloud Services",
        "category": "Software & Platforms",
        "definition": "Build and operate workloads using AWS services.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand AWS core infrastructure: Regions, Availability Zones, and global services.",
                    "Navigate the AWS Management Console and configure basic IAM users, groups, and policies.",
                    "Launch, connect to, and terminate virtual servers using Amazon EC2 and store files in Amazon S3.",
                ],
                "concepts_and_subskills": [
                    "AWS Regions and AZs",
                    "IAM users, groups, roles, and least privilege basics",
                    "Amazon EC2 instance types and SSH key pairs",
                    "Amazon S3 buckets, storage classes, and objects",
                    "AWS Billing console and Cost Explorer",
                ],
                "practical_exercises": [
                    {
                        "title": "Secure S3 Bucket & Web Server Launch",
                        "description": "Create a private S3 bucket with encryption at rest, and launch a t3.micro EC2 instance running a static web server.",
                        "task_type": "aws_setup",
                    }
                ],
                "expected_performance": "Provisions basic AWS compute and storage resources following core security guidelines.",
                "assessment_criteria": [
                    "S3 public access blocked by default",
                    "Least-privilege IAM policy without wildcard * admin permissions",
                    "Secure SSH key management",
                ],
                "evidence_of_proficiency": "Running EC2 instance and encrypted S3 bucket verified via AWS CLI.",
                "estimated_learning_hours": 15.0,
            },
            2: {
                "learning_outcomes": [
                    "Design and configure custom Virtual Private Clouds (VPC) with public/private subnets, Route Tables, and NAT Gateways.",
                    "Provision managed relational databases using Amazon RDS with multi-AZ failover and automated backups.",
                    "Manage security using Security Groups, Network ACLs, and AWS Secrets Manager.",
                ],
                "concepts_and_subskills": [
                    "Amazon VPC (CIDR blocks, Subnets, Internet Gateway, NAT Gateway)",
                    "Security Groups (stateful) vs Network ACLs (stateless)",
                    "Amazon RDS (Multi-AZ, Read Replicas, Parameter groups)",
                    "AWS Secrets Manager & IAM Roles for EC2 (Instance Profiles)",
                    "Application Load Balancer (ALB) and Auto Scaling Groups (ASG)",
                ],
                "practical_exercises": [
                    {
                        "title": "Highly Available 2-Tier VPC Architecture",
                        "description": "Construct a custom VPC across two AZs with public subnets hosting an ALB and private subnets hosting an Auto Scaling Group and Multi-AZ RDS Postgres.",
                        "task_type": "cloud_architecture",
                    }
                ],
                "expected_performance": "Autonomously architects secure 2-tier VPC infrastructure with load balancing and multi-AZ database persistence.",
                "assessment_criteria": [
                    "Database strictly isolated in private subnets with no public IP",
                    "Security groups tightly scoped to specific ports and source CIDRs/groups",
                    "Automated scaling and health check verification",
                ],
                "evidence_of_proficiency": "Operational multi-tier AWS infrastructure verified via Terraform / CloudFormation.",
                "estimated_learning_hours": 25.0,
            },
            3: {
                "learning_outcomes": [
                    "Build serverless event-driven architectures using AWS Lambda, API Gateway, SQS, SNS, and DynamoDB.",
                    "Deploy containerized workloads using Amazon ECS (Fargate) or Amazon EKS.",
                    "Implement Infrastructure as Code (IaC) using Terraform or AWS CDK.",
                ],
                "concepts_and_subskills": [
                    "AWS Lambda (triggers, concurrency, cold starts, dead-letter queues)",
                    "Amazon API Gateway (REST APIs, authorization, throttling)",
                    "Amazon SQS and SNS for decoupled asynchronous messaging",
                    "Amazon DynamoDB (Partition/Sort keys, Global Secondary Indexes)",
                    "Terraform / AWS CDK infrastructure automation",
                ],
                "practical_exercises": [
                    {
                        "title": "Serverless Event-Driven Order Processing Engine",
                        "description": "Deploy an asynchronous order pipeline where API Gateway triggers Lambda, enqueues to SQS, persists in DynamoDB, and sends SNS notifications.",
                        "task_type": "serverless_pipeline",
                    }
                ],
                "expected_performance": "Develops resilient serverless and containerized systems managed declaratively via Infrastructure as Code.",
                "assessment_criteria": [
                    "Zero server management overhead with robust dead-letter queue error handling",
                    "Efficient DynamoDB key design avoiding hot partitions",
                    "Repeatable, parameterized Terraform / CDK code",
                ],
                "evidence_of_proficiency": "Terraform / CDK repository deploying complete serverless application stack.",
                "estimated_learning_hours": 35.0,
            },
            4: {
                "learning_outcomes": [
                    "Architect multi-account enterprise landing zones using AWS Organizations, AWS Control Tower, and IAM Identity Center (SSO).",
                    "Optimize cloud costs and performance using AWS Compute Optimizer, Savings Plans, and S3 Lifecycle policies.",
                    "Implement defense-in-depth security: AWS WAF, AWS Shield, GuardDuty, AWS KMS customer managed keys, and Security Hub.",
                ],
                "concepts_and_subskills": [
                    "AWS Organizations & Service Control Policies (SCPs)",
                    "AWS KMS (Customer Managed Keys, key policies, envelope encryption)",
                    "AWS WAF rule sets and GuardDuty threat detection",
                    "FinOps cost optimization (Compute Savings Plans, S3 Intelligent-Tiering)",
                    "Direct Connect, Transit Gateway, and hybrid networking",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Landing Zone & Security Hardening",
                        "description": "Configure an AWS Control Tower multi-account structure with SCP guardrails, centralized CloudTrail auditing, and KMS envelope encryption.",
                        "task_type": "security_and_governance",
                    }
                ],
                "expected_performance": "Secures enterprise multi-account AWS environments, establishes guardrails, and optimizes cloud expenditure.",
                "assessment_criteria": [
                    "Strict SCP enforcement preventing root usage and unauthorized region access",
                    "End-to-end encryption with KMS customer managed keys",
                    "Measurable cost reduction through FinOps lifecycle policies",
                ],
                "evidence_of_proficiency": "Enterprise AWS Security Audit and Multi-Account Governance Blueprint.",
                "estimated_learning_hours": 45.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect mission-critical, globally distributed, multi-region active-active architectures with sub-minute RTO/RPO.",
                    "Establish enterprise cloud governance, Well-Architected Framework compliance, and regulatory alignment (HIPAA, PCI-DSS, SOC2).",
                    "Direct organizational cloud strategy, disaster recovery simulations, and enterprise cloud migrations at scale.",
                ],
                "concepts_and_subskills": [
                    "AWS Well-Architected Framework (6 pillars)",
                    "Multi-region active-active architectures (Aurora Global DB, DynamoDB Global Tables, Route 53 latency routing)",
                    "Chaos engineering and resilience testing (AWS Fault Injection Service)",
                    "Enterprise cloud migration strategies (7 Rs)",
                ],
                "practical_exercises": [
                    {
                        "title": "Multi-Region Active-Active Disaster Recovery Architecture",
                        "description": "Architect a globally distributed active-active banking platform across us-east-1 and eu-west-1 with automated DNS failover and global database replication.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal Cloud Architect setting organization-wide AWS strategy, Well-Architected standards, and global resilience.",
                "assessment_criteria": [
                    "Demonstrated RPO near zero and sub-minute RTO under region evacuation",
                    "Full alignment with AWS Well-Architected Framework best practices",
                    "Comprehensive regulatory audit and compliance sign-off",
                ],
                "evidence_of_proficiency": "Enterprise Multi-Region Cloud Architecture Blueprint and Disaster Recovery Plan.",
                "estimated_learning_hours": 55.0,
            },
        },
    },
    "S028": {
        "id": "S028",
        "name": "Electronic Health Records (EHR)",
        "category": "Software & Platforms",
        "definition": "Work with electronic health record systems and clinical workflows.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand core EHR concepts: patient charts, encounters, problem lists, allergies, and medication history.",
                    "Navigate clinical interfaces (Epic, Cerner/Oracle Health) to view patient demographics and lab results.",
                    "Understand clinical documentation standards and basic charting etiquette.",
                ],
                "concepts_and_subskills": [
                    "EHR components (Demographics, Problem List, Medications, Allergies)",
                    "Patient chart navigation & encounter types",
                    "Vital signs and laboratory result viewing",
                    "Clinical charting terminology and abbreviations",
                    "Basic patient privacy guidelines when accessing charts",
                ],
                "practical_exercises": [
                    {
                        "title": "Patient Chart Navigation & Summary",
                        "description": "Navigate a simulated EHR interface, locate a patient encounter, and summarize active diagnoses, medications, and latest vitals.",
                        "task_type": "ehr_chart_review",
                    }
                ],
                "expected_performance": "Accurately locates and extracts patient clinical information from EHR charts under supervision.",
                "assessment_criteria": [
                    "Accurate identification of active vs resolved problems",
                    "Zero confusion between allergy alerts and medications",
                    "Strict adherence to chart access privacy rules",
                ],
                "evidence_of_proficiency": "Completed patient clinical summary report from EHR test environment.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Configure clinical order sets, documentation templates, and smart phrases (SmartTools / AutoText).",
                    "Review clinical documentation workflows: inpatient admission, progress notes, and discharge summaries.",
                    "Extract structured EHR data using standard reporting reporting workbench tools.",
                ],
                "concepts_and_subskills": [
                    "Order Sets and CPOE (Computerized Provider Order Entry)",
                    "Clinical documentation templates (SmartForms, Flowsheets)",
                    "Inpatient vs Outpatient workflow differentiation",
                    "Reporting Workbench / Clinical reporting queries",
                    "Audit trail logging of chart modifications",
                ],
                "practical_exercises": [
                    {
                        "title": "Clinical Order Set & Template Configuration",
                        "description": "Configure an ambulatory diabetes management order set with standardized lab orders, medication alerts, and clinical documentation flowsheets.",
                        "task_type": "order_set_configuration",
                    }
                ],
                "expected_performance": "Autonomously configures clinical documentation templates, order sets, and executes reporting queries.",
                "assessment_criteria": [
                    "Order set follows evidence-based clinical guidelines",
                    "Template documentation accelerates clinician entry",
                    "Accurate report query results matching clinical criteria",
                ],
                "evidence_of_proficiency": "Configured EHR order set specification and validated clinical report output.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Implement Clinical Decision Support (CDS) alerts and rules to prevent drug-drug interactions and care gaps.",
                    "Build EHR data extraction pipelines leveraging backend database schemas (Epic Clarity/Caboodle, Cerner Millennium).",
                    "Analyze clinician EHR burden and documentation efficiency using access logs and time-in-notes metrics.",
                ],
                "concepts_and_subskills": [
                    "Clinical Decision Support (CDS) rule engines",
                    "Alert fatigue mitigation strategies",
                    "EHR relational reporting schemas (Clarity / Caboodle / Millennium)",
                    "SQL data extraction for quality measures (HEDIS, MIPS)",
                    "EHR clinician efficiency analytics (Signal / Lights On)",
                ],
                "practical_exercises": [
                    {
                        "title": "CDS Alert Optimization & Quality Metric Extraction",
                        "description": "Design a high-specificity CDS rule for acute kidney injury detection, and write a SQL extraction script against the reporting database for annual quality reporting.",
                        "task_type": "cds_and_reporting",
                    }
                ],
                "expected_performance": "Designs evidence-based CDS alerts with minimal clinician friction and writes complex reporting database queries.",
                "assessment_criteria": [
                    "Alert firing specificity >90% minimizing alert fatigue",
                    "Accurate SQL data extraction conforming to CMS/HEDIS specifications",
                    "Robust exception handling in clinical rules",
                ],
                "evidence_of_proficiency": "CDS rule specification document and SQL extraction package for healthcare quality metrics.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Integrate EHR systems with external applications using SMART on FHIR, CDS Hooks, and HL7 interfaces.",
                    "Optimize EHR database performance, ETL transformations from transactional to analytical databases, and data warehousing.",
                    "Manage EHR upgrade validation, clinical regression testing, and interface engine monitoring.",
                ],
                "concepts_and_subskills": [
                    "SMART on FHIR app launch context & token exchange",
                    "CDS Hooks specification (patient-view, order-select, order-sign)",
                    "Interface engine integration (Mirth Connect, Cloverleaf, Corepoint)",
                    "EHR upgrade testing methodologies and automated test harnesses",
                    "High-availability EHR database infrastructure",
                ],
                "practical_exercises": [
                    {
                        "title": "SMART on FHIR Clinical App Integration",
                        "description": "Embed an external risk calculator into the EHR workflow using SMART on FHIR authorization and CDS Hooks, passing patient clinical context seamlessly.",
                        "task_type": "ehr_interoperability",
                    }
                ],
                "expected_performance": "Engineers seamless EHR integration with external digital health platforms via SMART on FHIR and CDS Hooks.",
                "assessment_criteria": [
                    "Successful bidirectional SMART on FHIR launch within EHR sandbox",
                    "Zero latency degradation during clinical chart opening",
                    "Bulletproof patient identity validation across interfaces",
                ],
                "evidence_of_proficiency": "Functional SMART on FHIR application integration package and architectural review document.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise health system EHR strategies, multi-hospital consolidation, and cloud migration roadmaps.",
                    "Establish health system clinical governance, clinician usability councils, and regulatory compliance (21st Century Cures Act).",
                    "Direct EHR modernization, ambient AI scribe integration, and strategic clinical informatics roadmaps.",
                ],
                "concepts_and_subskills": [
                    "Enterprise EHR governance and medical executive committee alignment",
                    "21st Century Cures Act information blocking rules compliance",
                    "Ambient clinical AI integration architectures",
                    "Health system EHR acquisition, migration, and rationalization strategy",
                ],
                "practical_exercises": [
                    {
                        "title": "Health System Enterprise EHR Architecture & AI Strategy",
                        "description": "Formulate a 5-year enterprise EHR modernization roadmap incorporating ambient AI documentation, cloud hosting migration, and multi-facility consolidation.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Chief Medical Information Officer / Chief Health Informatics Architect setting enterprise EHR technical and clinical strategies.",
                "assessment_criteria": [
                    "Full regulatory compliance with federal interoperability mandates",
                    "Measurable reduction in clinician documentation burnout",
                    "Seamless clinical data consolidation across healthcare facilities",
                ],
                "evidence_of_proficiency": "Health System Enterprise Clinical Systems Architecture and AI Adoption Strategy Blueprint.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S037": {
        "id": "S037",
        "name": "Cloud Data Warehousing",
        "category": "Software & Platforms",
        "definition": "Use cloud data warehouse platforms for analytical workloads.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand cloud data warehouse architectures: separation of storage and compute.",
                    "Create databases, schemas, tables, and internal/external stages in Snowflake or BigQuery.",
                    "Load flat files (CSV, Parquet, JSON) into tables using COPY INTO commands.",
                ],
                "concepts_and_subskills": [
                    "Storage vs Compute decoupling",
                    "Snowflake / BigQuery / Redshift architecture",
                    "Databases, schemas, and role permissions",
                    "Internal and External stages (S3 / GCS integration)",
                    "COPY INTO command and file formats",
                ],
                "practical_exercises": [
                    {
                        "title": "Cloud Data Stage & Ingestion Pipeline",
                        "description": "Create an external stage pointing to S3, define a schema, and load 100,000 Parquet records into a Snowflake warehouse table.",
                        "task_type": "ingestion_task",
                    }
                ],
                "expected_performance": "Provisions tables and ingests structured/semi-structured files into cloud data warehouses under guidance.",
                "assessment_criteria": [
                    "Accurate stage and file format definitions",
                    "Successful COPY INTO execution without data truncation",
                    "Proper column data typing",
                ],
                "evidence_of_proficiency": "SQL ingestion worksheet and loaded table record count verification.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Query semi-structured data (JSON, VARIANT, ARRAY, OBJECT) using native query syntax (FLATTEN, JSON path).",
                    "Manage compute virtual warehouses: sizing (XS to 4XL), auto-suspend, and auto-resume policies.",
                    "Implement Time Travel and Zero-Copy Cloning for table backup and testing.",
                ],
                "concepts_and_subskills": [
                    "Querying JSON (colon operator, FLATTEN, LATERAL)",
                    "Virtual warehouse sizing and credit consumption management",
                    "Time Travel (AT, BEFORE timestamp or query ID)",
                    "Zero-Copy Cloning (CLONE database/schema/table)",
                    "Micro-partitions and metadata clustering basics",
                ],
                "practical_exercises": [
                    {
                        "title": "JSON Flattening & Zero-Copy Testing Environment",
                        "description": "Parse nested customer event JSON arrays into structured relational views, and clone production schemas into a staging test environment instantly.",
                        "task_type": "warehouse_operations",
                    }
                ],
                "expected_performance": "Autonomously parses semi-structured payloads, configures warehouse auto-suspend, and uses Time Travel.",
                "assessment_criteria": [
                    "Accurate lateral flattening of multi-level JSON arrays",
                    "Zero-copy clone created without incurring additional storage costs",
                    "Appropriate warehouse sizing preventing idle credit waste",
                ],
                "evidence_of_proficiency": "Validated SQL transformation script querying JSON and verified cloned test schema.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Implement continuous automated streaming ingestion using Snowpipe or BigQuery Streaming API.",
                    "Design clustering strategies (Clustering Keys, Search Optimization Service, BigQuery Partitioning/Clustering).",
                    "Implement Data Governance: Dynamic Data Masking, Row Access Policies, and Object Tagging.",
                ],
                "concepts_and_subskills": [
                    "Snowpipe auto-ingestion with SQS event notifications",
                    "Micro-partition pruning and clustering depth analysis",
                    "Dynamic Data Masking policies (protecting PII/PCI)",
                    "Row Access Policies (multi-tenant tenant isolation)",
                    "Streams and Tasks for automated CDC (Change Data Capture)",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated CDC Pipeline with Dynamic PII Masking",
                        "description": "Build a Snowpipe/Tasks pipeline capturing changed customer records, updating a dimensional table, and applying dynamic masking hiding social security numbers from analysts.",
                        "task_type": "cdc_pipeline",
                    }
                ],
                "expected_performance": "Designs automated ingestion pipes, configures clustering keys, and enforces column-level dynamic data masking.",
                "assessment_criteria": [
                    "Real-time event-driven pipe ingestion with zero manual intervention",
                    "Verified dynamic masking preventing unauthorized PII visibility",
                    "Effective partition pruning reducing scanned data volumes",
                ],
                "evidence_of_proficiency": "Automated data warehouse pipeline script with verified masking policy behavior.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize cloud warehouse cost and query performance: identify spilling to local/remote storage and tune concurrency.",
                    "Architect multi-cluster warehouses and query acceleration services for concurrent enterprise workloads.",
                    "Implement cross-cloud and cross-region data sharing (Snowflake Secure Data Sharing, Delta Sharing).",
                ],
                "concepts_and_subskills": [
                    "Query profile analysis (Memory Spilling, Join explosion, Partition scanning)",
                    "Multi-cluster warehouse auto-scaling policies (Standard vs Economy)",
                    "Secure Data Sharing without data duplication",
                    "Warehouse credit governance and resource monitors",
                    "FinOps optimization for cloud data platforms",
                ],
                "practical_exercises": [
                    {
                        "title": "Warehouse FinOps Audit & Concurrency Tuning",
                        "description": "Profile expensive warehouse queries spilling terabytes to remote disk, refactor query join structures and clustering, reducing monthly credit burn by 40%.",
                        "task_type": "finops_tuning",
                    }
                ],
                "expected_performance": "Diagnoses storage spilling, tunes multi-cluster auto-scaling, and reduces enterprise warehouse expenditure.",
                "assessment_criteria": [
                    "Elimination of remote disk spilling in query profiles",
                    "Demonstrated reduction in query execution credits",
                    "Secure, zero-copy sharing established with external partners",
                ],
                "evidence_of_proficiency": "Cloud Data Warehouse Cost and Performance Optimization Audit Report.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise data mesh and lakehouse foundations across hybrid cloud and multi-cloud environments.",
                    "Establish enterprise data warehouse governance, security, and global regulatory compliance (GDPR, HIPAA, SOC2).",
                    "Direct strategic modernization roadmaps migrating legacy on-prem appliances (Teradata, Netezza, Exadata) to cloud platforms.",
                ],
                "concepts_and_subskills": [
                    "Enterprise Data Lakehouse architecture (Snowflake + Iceberg / BigQuery BigLake)",
                    "Legacy appliance migration patterns (Teradata / Exadata to Cloud DW)",
                    "Multi-cloud data mesh topology and global cataloging",
                    "Enterprise data platform ROI and executive financial modeling",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Cloud Data Warehouse Migration & Governance Blueprint",
                        "description": "Architect a comprehensive migration strategy moving a 5-petabyte on-premises legacy data warehouse to Snowflake/BigQuery with unified governance.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal Data Warehouse Architect directing enterprise analytical platforms, legacy migrations, and lakehouse strategies.",
                "assessment_criteria": [
                    "Robust architectural roadmap with minimal business disruption",
                    "Unified security and governance across petabyte-scale assets",
                    "Compelling FinOps TCO business case",
                ],
                "evidence_of_proficiency": "Enterprise Cloud Data Warehouse Architecture Blueprint and Migration Strategy Document.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S047": {
        "id": "S047",
        "name": "QlikView",
        "category": "Software & Platforms",
        "definition": "Build associative dashboards in the legacy QlikView product.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand QlikView's Associative Data Engine: green (selected), white (associated), and gray (excluded) states.",
                    "Load basic data tables into QlikView (.qvw) using the Script Editor.",
                    "Create simple sheets, list boxes, bar charts, and multi-boxes.",
                ],
                "concepts_and_subskills": [
                    "Associative Engine principles (Green, White, Gray states)",
                    "Script Editor basics (LOAD ... FROM / RESIDENT)",
                    "List Boxes and Multi-boxes",
                    "Sheet layout and visual formatting",
                    "Reloading data in QlikView Desktop",
                ],
                "practical_exercises": [
                    {
                        "title": "Associative Exploration Dashboard",
                        "description": "Load customer order data, configure list boxes for Country and Category, and observe associative filtering across visual sheets.",
                        "task_type": "qlik_app",
                    }
                ],
                "expected_performance": "Builds basic QlikView applications with associative list boxes and clean script loading under supervision.",
                "assessment_criteria": [
                    "Clean data reload without script errors",
                    "Proper associative green/white/gray state functioning",
                    "Legible chart presentation",
                ],
                "evidence_of_proficiency": "Working QlikView application file (.qvw) with interactive selections.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Resolve synthetic keys and circular references in the QlikView data model.",
                    "Implement a multi-tier QVD (QlikView Data) extraction and transformation architecture.",
                    "Write basic aggregation expressions and conditional dimensions.",
                ],
                "concepts_and_subskills": [
                    "Synthetic keys ($Syn) and circular reference resolution",
                    "QVD file generation (STORE table INTO file.qvd)",
                    "QVD optimized load vs non-optimized load",
                    "Concatenate and Join script statements",
                    "Table viewer inspection",
                ],
                "practical_exercises": [
                    {
                        "title": "3-Tier QVD Architecture & Synthetic Key Elimination",
                        "description": "Build an extraction script saving raw tables into QVDs, resolve a synthetic key by renaming fields or using Qualify, and build a clean star model.",
                        "task_type": "qvd_architecture",
                    }
                ],
                "expected_performance": "Autonomously builds 3-tier QVD data pipelines and resolves circular references in data models.",
                "assessment_criteria": [
                    "Complete elimination of synthetic keys ($Syn)",
                    "Optimized QVD loads verified in reload log",
                    "Clean star/snowflake schema in Table Viewer",
                ],
                "evidence_of_proficiency": "QlikView script files demonstrating 3-tier QVD generation and clean data model.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Write complex Set Analysis expressions ({<Field = {'Value'}>}, p(), e() operators).",
                    "Implement Section Access security for user and role-based data reduction.",
                    "Configure automated task reloads and distribution in QlikView Management Console (QMC / Publisher).",
                ],
                "concepts_and_subskills": [
                    "Set Analysis syntax (Modifiers, Identifiers, Operators)",
                    "Set analysis with dollar-sign expansion ($(=Max(Year)))",
                    "Section Access (ACCESS, USERID, REDUCTION fields)",
                    "QMC Publisher task dependencies and distribution",
                    "Document Chaining and triggers",
                ],
                "practical_exercises": [
                    {
                        "title": "Year-over-Year Set Analysis & Section Access",
                        "description": "Author Set Analysis formulas for Prior Year Sales and Current Year Sales, and configure Section Access restricting sales reps to their assigned accounts.",
                        "task_type": "advanced_qlik_app",
                    }
                ],
                "expected_performance": "Designs complex Set Analysis expressions, enforces Section Access security, and manages QMC tasks.",
                "assessment_criteria": [
                    "Accurate Set Analysis calculations across complex user selections",
                    "Bulletproof Section Access data reduction verified across test credentials",
                    "Clean QMC task scheduling without reload failures",
                ],
                "evidence_of_proficiency": "Enterprise QlikView application with verified Section Access and Set Analysis formulas.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize memory footprint and calculation speed of large QlikView documents in RAM.",
                    "Diagnose memory bloat: identify high-cardinality keys, timestamp splits, and inefficient aggregations.",
                    "Design high-availability QlikView Server clusters and Publisher load-balancing.",
                ],
                "concepts_and_subskills": [
                    "In-memory VertiQlik engine mechanics",
                    "RAM optimization (Field formatting, Autonumber, timestamp dropping)",
                    "QlikView Governance Dashboard usage",
                    "Server clustering and QVS memory allocation settings",
                    "Direct Discovery for hybrid big data querying",
                ],
                "practical_exercises": [
                    {
                        "title": "QlikView RAM Footprint & Calculation Optimization",
                        "description": "Analyze a bloated 15GB QlikView application, apply AutoNumber to synthetic composite keys, split timestamps, reducing memory consumption to 3.5GB.",
                        "task_type": "memory_optimization",
                    }
                ],
                "expected_performance": "Tunes large in-memory QlikView models, reduces server RAM bloat, and configures cluster publishing.",
                "assessment_criteria": [
                    "Demonstrated >60% memory reduction without functional loss",
                    "Fast sheet calculation speeds under concurrent user load",
                    "Zero server out-of-memory crashes",
                ],
                "evidence_of_proficiency": "QlikView Performance Optimization Audit Report and Governance Dashboard metrics.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise legacy BI modernization roadmaps migrating QlikView to modern BI (Qlik Sense, Power BI, or Tableau).",
                    "Govern corporate analytics risk, legacy software support lifecycles, and technical debt reduction.",
                    "Lead data migration: reverse engineer complex QlikView script logic into SQL/dbt data transformations.",
                ],
                "concepts_and_subskills": [
                    "QlikView to Qlik Sense / Power BI modernization methodology",
                    "Reverse engineering QlikView script logic into SQL / dbt models",
                    "Legacy software licensing, virtualization, and retirement governance",
                    "Enterprise analytics platform consolidation",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise QlikView Modernization & Migration Plan",
                        "description": "Audit an enterprise deployment of 200 QlikView apps, formulate automated conversion of QVD logic to modern cloud data warehouses, and execute migration roadmap.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal BI Modernization Architect directing transition from legacy QlikView to modern cloud analytics platforms.",
                "assessment_criteria": [
                    "Complete logical parity between legacy QlikView and target platform",
                    "Significant reduction in legacy software licensing and maintenance costs",
                    "Seamless user change management and training plan",
                ],
                "evidence_of_proficiency": "Enterprise BI Modernization Strategy Document and Legacy Migration Roadmap.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S048": {
        "id": "S048",
        "name": "Crystal Reports",
        "category": "Software & Platforms",
        "definition": "Design and maintain fixed-layout reports in SAP Crystal Reports.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand Crystal Reports architecture: report sections (Header, Details, Footer).",
                    "Connect Crystal Reports to relational database tables and ODBC data sources.",
                    "Format text fields, numbers, currency, and configure page breaks for fixed-layout pagination.",
                ],
                "concepts_and_subskills": [
                    "Report Sections (Report Header, Page Header, Details, Page Footer, Report Footer)",
                    "Database Expert and table linking",
                    "Formatting fields and suppression properties",
                    "Fixed-layout pagination and page numbering",
                    "Preview mode vs Design mode",
                ],
                "practical_exercises": [
                    {
                        "title": "Standard Customer Invoice Report",
                        "description": "Design a pixel-perfect customer billing invoice with header company logo, line item details, and summary subtotal in the page footer.",
                        "task_type": "crystal_report",
                    }
                ],
                "expected_performance": "Builds clean pixel-perfect fixed-layout reports and invoices connected to relational tables.",
                "assessment_criteria": [
                    "Exact pixel alignment and margin consistency",
                    "Zero page overflow or awkward page breaks",
                    "Accurate summary totaling",
                ],
                "evidence_of_proficiency": "Sample compiled Crystal Report file (.rpt) with verified PDF export.",
                "estimated_learning_hours": 10.0,
            },
            2: {
                "learning_outcomes": [
                    "Group, sort, and summarize records using the Group Expert and Running Totals.",
                    "Write Crystal Syntax and Basic Syntax formulas in the Formula Workshop.",
                    "Create interactive Parameter Fields prompting users for date ranges and IDs upon refresh.",
                ],
                "concepts_and_subskills": [
                    "Group Expert and Group Header/Footer sections",
                    "Summary fields vs Running Total fields",
                    "Formula Workshop (Crystal Syntax: If-Then-Else, DateSerial, ToText)",
                    "Parameter Fields (Single value, range, dynamic picklists)",
                    "Record Selection Formula (Selection Expert)",
                ],
                "practical_exercises": [
                    {
                        "title": "Department Expense Grouped Report with Parameter",
                        "description": "Build a report grouping transactions by department and fiscal quarter, calculating running group totals, filtered by a date-range parameter.",
                        "task_type": "grouped_report",
                    }
                ],
                "expected_performance": "Autonomously builds grouped reports with running totals, parameters, and custom formulas.",
                "assessment_criteria": [
                    "Accurate grouping and group header suppression",
                    "Efficient Record Selection pushing filters to database engine",
                    "Proper running total reset conditions",
                ],
                "evidence_of_proficiency": "Grouped Crystal Report file with documented formula expressions.",
                "estimated_learning_hours": 18.0,
            },
            3: {
                "learning_outcomes": [
                    "Implement Subreports (linked vs unlinked) to embed complex nested data.",
                    "Write conditional suppression and dynamic formatting formulas based on data values.",
                    "Integrate reports into SAP BusinessObjects Enterprise or third-party web viewing applications.",
                ],
                "concepts_and_subskills": [
                    "Linked Subreports and shared variables (Shared NumberVar)",
                    "Conditional formatting (Format Editor X-2 formula buttons)",
                    "Section Expert properties (Suppress Blank Section, New Page After)",
                    "SAP BusinessObjects Enterprise (BOE) / Crystal Server scheduling",
                    "Exporting to PDF, Excel, and CSV programmatically",
                ],
                "practical_exercises": [
                    {
                        "title": "Multi-Section Regulatory Statement with Subreport",
                        "description": "Create a multi-page regulatory disclosure report embedding a linked payment history subreport with shared variable totals and conditional audit disclaimers.",
                        "task_type": "subreport_document",
                    }
                ],
                "expected_performance": "Designs complex multi-section reports with subreports, shared variables, and automated scheduling.",
                "assessment_criteria": [
                    "Correct shared variable passing between subreport and main report",
                    "Dynamic suppression preventing blank white space",
                    "Flawless multi-page pagination under variable row counts",
                ],
                "evidence_of_proficiency": "Complex Crystal Report (.rpt) featuring linked subreports and conditional formatting.",
                "estimated_learning_hours": 28.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize slow-running reports: eliminate client-side evaluation and enforce SQL Query Engine pushdown.",
                    "Convert legacy DAO/ODBC connections to modern OLE DB / JDBC drivers.",
                    "Implement automated batch report generation and distribution using Crystal Reports SDK (.NET / Java).",
                ],
                "concepts_and_subskills": [
                    "Show SQL Query inspection and SQL Pushdown optimization",
                    "Elimination of slow evaluation time in formulas (WhileReadingRecords vs WhilePrintingRecords)",
                    "Crystal Reports .NET SDK (ReportDocument, ExportToDisk)",
                    "Subreport query minimization to prevent N+1 database calls",
                ],
                "practical_exercises": [
                    {
                        "title": "Report Performance Optimization & Automated C# Exporter",
                        "description": "Refactor a report with 15 slow subreports into a single SQL Stored Procedure datasource, and automate daily PDF export via a C# console app.",
                        "task_type": "sdk_automation",
                    }
                ],
                "expected_performance": "Optimizes report query pushdown, rewrites subreports into stored procedures, and automates export via SDK.",
                "assessment_criteria": [
                    "Demonstrated >10x reduction in report generation time",
                    "Complete pushdown of record filtering to database",
                    "Reliable automated batch PDF generation via SDK",
                ],
                "evidence_of_proficiency": "Optimized .rpt file, database stored procedure, and automated SDK script.",
                "estimated_learning_hours": 38.0,
            },
            5: {
                "learning_outcomes": [
                    "Govern enterprise legacy reporting systems and lead strategic migration off Crystal Reports.",
                    "Formulate migration roadmaps converting thousands of legacy .rpt templates to modern cloud reporting tools (Power BI Paginated Reports / SSRS / JasperReports).",
                    "Ensure compliance with legal formatting, tax invoicing, and regulatory print archiving standards.",
                ],
                "concepts_and_subskills": [
                    "Legacy reporting rationalization and cataloging",
                    "Automated template migration to Power BI Paginated Reports (RDL)",
                    "Legal and regulatory fixed-layout compliance",
                    "Legacy license retirement and enterprise TCO reduction",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Crystal Reports Modernization & RDL Migration",
                        "description": "Audit an enterprise repository of 500 legacy Crystal Reports, catalog dependencies, and engineer an automated migration pipeline to Power BI Paginated Reports.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal Enterprise Reporting Architect directing modernization away from legacy Crystal Reports to modern reporting platforms.",
                "assessment_criteria": [
                    "100% visual and mathematical parity in migrated RDL reports",
                    "Complete decommissioning of legacy Crystal Server infrastructure",
                    "Audit sign-off for statutory and legal invoicing templates",
                ],
                "evidence_of_proficiency": "Enterprise Reporting Modernization Strategy and Crystal-to-PowerBI Migration Specification.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
    "S052": {
        "id": "S052",
        "name": "Informatica PowerCenter",
        "category": "Software & Platforms",
        "definition": "Develop on-premises ETL mappings and workflows in Informatica PowerCenter.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand Informatica PowerCenter client tools: Designer, Workflow Manager, Workflow Monitor, and Repository Manager.",
                    "Create simple mappings using Source Qualifier, Expression, and Target definitions.",
                    "Create, execute, and monitor basic workflows and sessions in Workflow Monitor.",
                ],
                "concepts_and_subskills": [
                    "PowerCenter Client Tools overview",
                    "Source Qualifier transformation (SQL query generation)",
                    "Expression transformation (basic calculations and conversions)",
                    "Target Definition and relational database loading",
                    "Workflow Monitor session log inspection",
                ],
                "practical_exercises": [
                    {
                        "title": "Basic File-to-Database ETL Mapping",
                        "description": "Design an Informatica mapping extracting customer records from a flat file, trimming whitespace in an Expression transformation, and loading into a relational staging table.",
                        "task_type": "informatica_mapping",
                    }
                ],
                "expected_performance": "Designs and executes basic PowerCenter mappings with clean session logs under supervision.",
                "assessment_criteria": [
                    "Valid mapping syntax without unlinked ports",
                    "Clean session execution in Workflow Monitor (Status: Succeeded)",
                    "Accurate row counts loaded into target table",
                ],
                "evidence_of_proficiency": "Exported PowerCenter mapping XML file and clean session execution log.",
                "estimated_learning_hours": 15.0,
            },
            2: {
                "learning_outcomes": [
                    "Utilize core transformations: Lookup (Connected and Unconnected), Filter, Router, Aggregator, and Joiner.",
                    "Configure session properties: commit intervals, pre/post SQL commands, and reject files.",
                    "Manage parameter files to configure environment variables and database connections dynamically.",
                ],
                "concepts_and_subskills": [
                    "Connected vs Unconnected Lookup transformations",
                    "Router transformation (multi-branch routing) vs Filter",
                    "Joiner transformation (Master vs Detail tables)",
                    "Aggregator transformation and sorted input optimization",
                    "Parameter files (.prm) for database connections and folder paths",
                ],
                "practical_exercises": [
                    {
                        "title": "Multi-Branch Sales Enrichment Pipeline",
                        "description": "Build an ETL mapping using a Lookup to fetch product master pricing, a Router to split valid orders from erroneous records, and write errors to a reject file.",
                        "task_type": "etl_pipeline",
                    }
                ],
                "expected_performance": "Autonomously builds multi-transformation mappings, lookup caches, and parameter-driven sessions.",
                "assessment_criteria": [
                    "Correct Lookup cache configuration (persistent vs shared)",
                    "Accurate Router condition logic capturing all data edge cases",
                    "Proper session parameterization without hardcoded credentials",
                ],
                "evidence_of_proficiency": "Complex PowerCenter mapping and parameter file with verified output data.",
                "estimated_learning_hours": 25.0,
            },
            3: {
                "learning_outcomes": [
                    "Implement Slow Changing Dimensions (SCD Type 1, Type 2 with date ranges and flags).",
                    "Design high-throughput mappings using Source Qualifier SQL overrides, Update Strategy, and Stored Procedure transformations.",
                    "Construct automated workflow schedules, event triggers, and error notification emails.",
                ],
                "concepts_and_subskills": [
                    "SCD Type 1 and Type 2 implementation patterns",
                    "Update Strategy transformation (DD_INSERT, DD_UPDATE, DD_DELETE)",
                    "Source Qualifier SQL Override optimization",
                    "Workflow event tasks, decision tasks, and email tasks",
                    "Session error thresholds and rollback segments",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated SCD Type 2 Customer Dimension Pipeline",
                        "description": "Build an SCD Type 2 mapping detecting attribute changes, expiring old records with effective end dates, and inserting new active records with Update Strategy.",
                        "task_type": "scd_pipeline",
                    }
                ],
                "expected_performance": "Designs complex SCD Type 2 data warehouse pipelines and automated orchestration workflows.",
                "assessment_criteria": [
                    "Flawless SCD Type 2 history preservation without overlapping date ranges",
                    "Correct Update Strategy target table flagging",
                    "Robust workflow error recovery and alerting",
                ],
                "evidence_of_proficiency": "Tested SCD Type 2 mapping XML, workflow configuration, and data history verification query.",
                "estimated_learning_hours": 35.0,
            },
            4: {
                "learning_outcomes": [
                    "Optimize PowerCenter session performance: identify reader, transformation, and writer bottlenecks.",
                    "Configure pipeline partitioning (Round-Robin, Hash, Key-Range) to scale throughput across CPU cores.",
                    "Tune cache sizes (Index Cache, Data Cache for Lookup/Aggregator) and DTM buffer memory allocations.",
                ],
                "concepts_and_subskills": [
                    "Session Performance Analyzer (Reader, Transformation, Writer thread runtimes)",
                    "DTM Buffer Size and Buffer Block Size tuning",
                    "Pipeline Partitioning (Round Robin, Key Range, Hash)",
                    "Index Cache and Data Cache calculation formulas",
                    "Pushdown Optimization (Full, Source, Target pushdown)",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Pipeline Performance & Pushdown Tuning",
                        "description": "Diagnose an ETL job taking 6 hours, tune DTM memory, configure 4-way pipeline partitioning, and enable Source Pushdown to cut runtime to 35 minutes.",
                        "task_type": "performance_tuning",
                    }
                ],
                "expected_performance": "Diagnoses low-level DTM bottlenecks, tunes memory caches, and configures multi-threaded pipeline partitioning.",
                "assessment_criteria": [
                    "Demonstrated >5x throughput improvement",
                    "Elimination of cache paging to disk",
                    "Seamless Pushdown Optimization execution",
                ],
                "evidence_of_proficiency": "PowerCenter Performance Tuning Benchmark Report with before/after session statistics.",
                "estimated_learning_hours": 45.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise PowerCenter domain high-availability, grid server clustering, and repository disaster recovery.",
                    "Establish enterprise data integration standards, security policies, and metadata governance.",
                    "Lead strategic cloud migration roadmaps transitioning PowerCenter ETL to modern cloud engines (Informatica IDMC, dbt, Spark, Snowflake).",
                ],
                "concepts_and_subskills": [
                    "Informatica Domain Architecture (Integration Service, Repository Service, Node Grid)",
                    "High Availability, failover recovery, and master gateway elections",
                    "Repository deployment groups, versioning, and migration promotion",
                    "PowerCenter to Cloud Migration (IDMC / dbt / Cloud DW modernization)",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise ETL Modernization & Cloud Migration Blueprint",
                        "description": "Audit an enterprise repository of 1,200 PowerCenter mappings, formulate an automated migration to dbt/Snowflake, and engineer coexistence during cutover.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal Data Integration Architect governing enterprise PowerCenter domains and directing cloud ETL modernization.",
                "assessment_criteria": [
                    "High-availability grid architecture supporting thousands of daily workflows",
                    "Seamless migration roadmap eliminating legacy technical debt",
                    "Rigorous compliance and audit sign-off",
                ],
                "evidence_of_proficiency": "Enterprise Data Integration Strategy Document and Modernization Blueprint.",
                "estimated_learning_hours": 55.0,
            },
        },
    },
}

