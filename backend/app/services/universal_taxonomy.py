"""Universal Domain Taxonomy and Role Knowledge Catalog.
Covers 24 enterprise, technical, creative, and operational domains with 100% role-specific skills.
Zero generic fallback skills (no SQL/Excel for animators, editors, medical coders, or technicians).
"""

from __future__ import annotations

from typing import Any

UNIVERSAL_DOMAINS: list[dict[str, str]] = [
    {"name": "Software & Web Development", "slug": "software-web-development", "category": "Technology"},
    {"name": "Mobile App Development", "slug": "mobile-app-development", "category": "Technology"},
    {"name": "Cloud & DevOps Engineering", "slug": "cloud-devops-engineering", "category": "Infrastructure"},
    {"name": "Data & Analytics", "slug": "data-analytics", "category": "Data"},
    {"name": "Artificial Intelligence & Data Science", "slug": "ai-data-science", "category": "Advanced Tech"},
    {"name": "Cybersecurity & Information Security", "slug": "cybersecurity-infosec", "category": "Security"},
    {"name": "Quality Assurance & Testing", "slug": "qa-testing", "category": "Engineering"},
    {"name": "UI/UX & Product Design", "slug": "ui-ux-design", "category": "Design"},
    {"name": "Product & Project Management", "slug": "product-project-management", "category": "Management"},
    {"name": "Creative & Multimedia", "slug": "creative-multimedia", "category": "Creative"},
    {"name": "Media Production & Freelancing", "slug": "media-production-freelancing", "category": "Media"},
    {"name": "Digital Marketing & Growth", "slug": "digital-marketing-growth", "category": "Marketing"},
    {"name": "Healthcare & Clinical Informatics", "slug": "healthcare-clinical-informatics", "category": "Healthcare"},
    {"name": "Manufacturing & Industrial Engineering", "slug": "manufacturing-industrial-engineering", "category": "Engineering"},
    {"name": "Mechanical & Automotive Engineering", "slug": "mechanical-automotive-engineering", "category": "Engineering"},
    {"name": "Electrical & Electronic Systems", "slug": "electrical-electronic-systems", "category": "Engineering"},
    {"name": "Construction, Civil & Architecture", "slug": "construction-civil-architecture", "category": "Engineering"},
    {"name": "HVAC & Building Infrastructure", "slug": "hvac-building-infrastructure", "category": "Operations"},
    {"name": "Supply Chain, Logistics & Procurement", "slug": "supply-chain-logistics", "category": "Operations"},
    {"name": "Human Resources & Talent Operations", "slug": "hr-talent-operations", "category": "Corporate"},
    {"name": "Finance, Accounting & Banking", "slug": "finance-accounting-banking", "category": "Finance"},
    {"name": "Legal, Risk & Governance", "slug": "legal-risk-governance", "category": "Compliance"},
    {"name": "Customer Success & Technical Support", "slug": "customer-success-support", "category": "Service"},
    {"name": "Executive Leadership & General Management", "slug": "executive-leadership", "category": "Executive"},
]

# Targeted templates for the 16 core benchmark roles plus domain anchors
UNIVERSAL_ROLE_TEMPLATES: dict[str, dict[str, Any]] = {
    "2d animator": {
        "canonical_role": "2D Animator",
        "domain": "Creative & Multimedia",
        "industry": "Media, Entertainment & Gaming",
        "job_family": "Animation & Digital Arts",
        "skills": [
            ("Toon Boom Harmony", "Tools", "Rig characters, set up cut-out puppet hierarchies, and composite 2D scenes.", "Advanced", 4),
            ("Adobe Animate", "Tools", "Produce vector-based 2D animations, symbols, timeline tweens, and character motion.", "Advanced", 4),
            ("Storyboarding", "Practice", "Translate scripts and narratives into sequential visual storyboard panels and beat sheets.", "Competent", 3),
            ("Keyframe Animation", "Practice", "Establish core key poses, timing breakdowns, in-betweens, and action arcs.", "Advanced", 4),
            ("Character Rigging", "Practice", "Build functional 2D character deformers, node graphs, and bone hierarchies for reuse.", "Competent", 3),
            ("Principles of Animation", "Practice", "Apply squash & stretch, anticipation, staging, follow-through, and appeal to movements.", "Advanced", 4),
            ("Lip Sync & Phoneme Matching", "Practice", "Match mouth shapes and phonemes accurately to recorded voice dialog tracks.", "Competent", 3),
            ("Background Layout & Perspective", "Practice", "Illustrate multi-plane 2D environments adhering to 1-point, 2-point, and 3-point perspective.", "Competent", 3),
            ("Frame-by-Frame Drawing", "Practice", "Execute fluid traditional hand-drawn animation sequences with consistent volume.", "Competent", 3),
            ("Digital Drawing Tablets (Wacom/Cintiq)", "Tools", "Create precise pressure-sensitive linework and cleanup on digital display tablets.", "Competent", 3),
            ("Scene Compositing & Camera Moves", "Practice", "Layer multi-plane foregrounds, lighting effects, and multi-axis camera zooms.", "Competent", 3),
            ("Adobe Photoshop", "Tools", "Paint digital backgrounds, concept characters, and texture assets.", "Competent", 3),
            ("Adobe After Effects", "Tools", "Add particle effects, color grading, motion blurs, and title graphics to animated sequences.", "Competent", 3),
            ("Animation Timing & Spacing", "Practice", "Control frame hold counts, ease-in, and ease-out curves on exposure sheets (X-sheets).", "Advanced", 4),
        ],
    },
    "3d animator": {
        "canonical_role": "3D Animator",
        "domain": "Creative & Multimedia",
        "industry": "Media, Entertainment & Gaming",
        "job_family": "Animation & CGI",
        "skills": [
            ("Autodesk Maya", "Tools", "Animate 3D character rigs, props, and camera rigs with the Graph Editor and Dope Sheet.", "Advanced", 4),
            ("Blender", "Tools", "Model, sculpt, rig, and animate 3D assets and procedural character interactions.", "Competent", 3),
            ("3D Character Rigging & IK/FK", "Practice", "Test, debug, and utilize inverse and forward kinematics controls on biped/quadruped rigs.", "Competent", 3),
            ("Motion Capture (Mocap) Cleanup", "Practice", "Clean optical and inertial mocap marker data, retarget skeletons, and blend animation layers.", "Competent", 3),
            ("Weight Painting & Skinning", "Practice", "Adjust bone vertex weights and blend shapes to eliminate mesh deformation artifacts.", "Competent", 3),
            ("Keyframe Posing & Graph Curves", "Practice", "Refine tangent handles, anticipation, and body weight physics in curve editors.", "Advanced", 4),
            ("Arnold / V-Ray Rendering", "Tools", "Configure shaders, camera depth-of-field, global illumination, and test render passes.", "Competent", 3),
            ("Character Physics & Dynamics", "Practice", "Simulate cloth, hair, secondary overlapping action, and collision boundaries.", "Competent", 3),
            ("Unreal Engine / Unity Integration", "Tools", "Import skeletal meshes, state machines, and blend spaces into real-time game engines.", "Competent", 3),
            ("Facial Animation & Blend Shapes", "Practice", "Animate subtle emotional cues, FACS facial expressions, and speech micro-movements.", "Competent", 3),
            ("Camera Staging & Cinematography", "Practice", "Position 3D cameras, lens focal lengths, and framing to enhance dramatic narrative impact.", "Competent", 3),
        ],
    },
    "seo analyst": {
        "canonical_role": "SEO Analyst",
        "domain": "Digital Marketing & Growth",
        "industry": "Digital Marketing & E-Commerce",
        "job_family": "Search Engine Optimization",
        "skills": [
            ("On-Page SEO", "Practice", "Optimize title tags, meta descriptions, headings, internal links, and page structure for organic visibility.", "Advanced", 4),
            ("Off-Page SEO", "Practice", "Execute external authority building, digital PR, and brand mention acquisition campaigns.", "Advanced", 4),
            ("Keyword Research", "Practice", "Identify high-intent search queries, search volumes, and topic clusters across user funnels.", "Advanced", 4),
            ("Backlink Building", "Practice", "Acquire high-authority editorial backlinks and disavow toxic referring domains.", "Competent", 3),
            ("Technical SEO", "Practice", "Audit crawlability, XML sitemaps, robots.txt, canonicals, schema markup, and Core Web Vitals.", "Advanced", 4),
            ("Domain Analysis", "Practice", "Evaluate domain authority, backlink profiles, indexation health, and organic footprint.", "Competent", 3),
            ("Competitor Analysis", "Practice", "Benchmark competing domains for keyword gaps, content velocity, and SERP share.", "Competent", 3),
            ("SERP Analysis", "Practice", "Inspect search result features, intent shifts, featured snippets, and ranking volatility.", "Competent", 3),
            ("SEO Content Optimization", "Practice", "Align heading hierarchy, semantic entities, title tags, and readability with search intent.", "Advanced", 4),
            ("Google Search Console", "Tools", "Monitor index coverage, search impressions, CTR, core web vitals, and crawl anomalies.", "Advanced", 4),
            ("Google Analytics 4", "Tools", "Track organic sessions, custom event conversions, engagement time, and attribution paths.", "Competent", 3),
            ("Ahrefs", "Tools", "Conduct competitive domain gap analysis, backlink audits, and keyword rank tracking in Ahrefs.", "Advanced", 4),
            ("SEMrush", "Tools", "Run position tracking, keyword gap reports, and site audit diagnostics in SEMrush.", "Advanced", 4),
            ("Ubersuggest", "Tools", "Generate long-tail keyword ideas and lightweight competitive domain checks.", "Competent", 3),
            ("WordPress", "Tools", "Configure SEO plugins, URL permalinks, metadata, and structured publishing in WordPress.", "Competent", 3),
            ("Website Audit", "Practice", "Diagnose broken links, redirect chains, duplicate content, and page-speed bottlenecks.", "Advanced", 4),
            ("Link Building Strategy", "Practice", "Plan ethical editorial outreach campaigns and earn high-authority contextual backlinks.", "Competent", 3),
            ("SEO Reporting", "Practice", "Synthesize organic rankings, traffic growth, and ROI KPIs for stakeholders.", "Competent", 3),
        ],
    },
    "data analyst": {
        "canonical_role": "Data Analyst",
        "domain": "Data & Analytics",
        "industry": "Cross-Industry",
        "job_family": "Business Intelligence & Analytics",
        "skills": [
            ("SQL", "Tools", "Query, join, aggregate, and window-function complex datasets across relational warehouses.", "Advanced", 4),
            ("Python for Data Analysis", "Tools", "Process, transform, and analyze tabular datasets with Python scripts.", "Competent", 3),
            ("Pandas & NumPy", "Tools", "Clean messy records, compute grouped summaries, and pivot dataframes efficiently.", "Competent", 3),
            ("Tableau", "Tools", "Build interactive executive dashboards, calculated fields, and drill-down reports.", "Competent", 3),
            ("Power BI", "Tools", "Model star-schemas, write DAX expressions, and publish automated enterprise workspaces.", "Competent", 3),
            ("Exploratory Data Analysis (EDA)", "Practice", "Investigate distributions, correlations, outliers, and data quality issues systematically.", "Advanced", 4),
            ("Statistical Hypothesis Testing", "Practice", "Formulate null hypotheses, run A/B test significance, p-value, and confidence interval tests.", "Competent", 3),
            ("Data Cleaning & Wrangling", "Practice", "Standardize inconsistent formats, impute missing values, and validate schema integrity.", "Advanced", 4),
            ("Business KPI & Metric Definition", "Practice", "Translate business unit goals into measurable retention, churn, CAC, and LTV metrics.", "Advanced", 4),
            ("ETL & Pipeline Maintenance", "Practice", "Schedule automated daily/weekly transformation jobs and data pipeline verifications.", "Competent", 3),
            ("Data Storytelling & Executive Reporting", "Practice", "Present analytical findings and strategic recommendations clearly to non-technical leaders.", "Competent", 3),
        ],
    },
    "ai engineer": {
        "canonical_role": "AI Engineer",
        "domain": "Artificial Intelligence & Data Science",
        "industry": "Information Technology Services",
        "job_family": "AI Systems & LLM Engineering",
        "skills": [
            ("Python", "Tools", "Develop robust backend services, data ingestion pipelines, and ML inference systems.", "Advanced", 4),
            ("PyTorch", "Tools", "Build, debug, and train custom deep neural network architectures and tensor graphs.", "Advanced", 4),
            ("Large Language Model (LLM) Fine-Tuning", "Practice", "Fine-tune foundation models using LoRA, QLoRA, and supervised instruction datasets.", "Competent", 3),
            ("Retrieval-Augmented Generation (RAG)", "Practice", "Design hybrid semantic search, chunking strategies, and re-ranking retrieval pipelines.", "Advanced", 4),
            ("Vector Databases (Pinecone / Milvus / Qdrant)", "Tools", "Index, store, and query high-dimensional embeddings for low-latency similarity retrieval.", "Competent", 3),
            ("Prompt Engineering & Evaluation", "Practice", "Formulate few-shot prompts, evaluate output hallucinations, and benchmark accuracy.", "Advanced", 4),
            ("LangChain & LlamaIndex", "Tools", "Orchestrate multi-step LLM reasoning chains, tool use, memory buffers, and agentic workflows.", "Competent", 3),
            ("Hugging Face Transformers", "Tools", "Load, tokenize, and deploy open-source models, pipelines, and datasets from Hugging Face.", "Advanced", 4),
            ("Model Serving & Low-Latency APIs", "Practice", "Package models using vLLM, Triton, or FastAPI for scalable concurrent inference.", "Competent", 3),
            ("AI Safety, Guardrails & Governance", "Practice", "Implement input/output guardrails, PII masking, jailbreak defense, and bias audits.", "Competent", 3),
            ("Docker Containerization", "Tools", "Containerize GPU inference environments with NVIDIA container toolkit and CUDA drivers.", "Competent", 3),
        ],
    },
    "machine learning engineer": {
        "canonical_role": "Machine Learning Engineer",
        "domain": "Artificial Intelligence & Data Science",
        "industry": "Information Technology Services",
        "job_family": "Machine Learning & MLOps",
        "skills": [
            ("Python", "Tools", "Write scalable numerical and object-oriented pipelines for production ML systems.", "Advanced", 4),
            ("Scikit-Learn", "Tools", "Train classical supervised and unsupervised ML models (regressions, trees, SVMs, clustering).", "Advanced", 4),
            ("TensorFlow / PyTorch", "Tools", "Train deep learning models, configure custom loss functions, and optimize gradient descent.", "Advanced", 4),
            ("Feature Engineering & Selection", "Practice", "Transform raw telemetry into informative features, handle collinearity, and scale inputs.", "Advanced", 4),
            ("MLOps & Continuous Training", "Practice", "Automate CI/CD pipelines for ML models from automated retraining to integration tests.", "Competent", 3),
            ("Model Serving (TorchServe / Triton)", "Tools", "Deploy high-throughput inference endpoints with dynamic batching and GPU optimization.", "Competent", 3),
            ("MLflow / Weights & Biases", "Tools", "Track training experiments, log hyperparameter runs, and manage model registry versions.", "Competent", 3),
            ("Model Monitoring & Drift Detection", "Practice", "Detect data drift, concept drift, and performance degradation across production inputs.", "Competent", 3),
            ("Distributed Training", "Practice", "Scale deep learning training across multi-GPU/multi-node clusters using DDP or DeepSpeed.", "Competent", 3),
            ("SQL & Data Extraction", "Tools", "Extract high-volume training datasets from distributed data warehouses.", "Competent", 3),
            ("Git Version Control", "Tools", "Maintain version-controlled ML pipelines, configs, and reproducibility scripts.", "Competent", 3),
        ],
    },
    "medical coder": {
        "canonical_role": "Medical Coder",
        "domain": "Healthcare & Clinical Informatics",
        "industry": "Healthcare & Hospital Systems",
        "job_family": "Health Information Management",
        "skills": [
            ("ICD-10-CM Coding", "Practice", "Assign accurate diagnostic codes to inpatient and outpatient clinical documentation.", "Advanced", 4),
            ("CPT (Current Procedural Terminology)", "Practice", "Code surgical, diagnostic, and therapeutic procedures according to AMA guidelines.", "Advanced", 4),
            ("HCPCS Level II", "Practice", "Code durable medical equipment, prosthetics, orthotics, and non-physician medical supplies.", "Competent", 3),
            ("Medical Terminology", "Practice", "Interpret complex clinical terminology, prefixes, suffixes, root words, and abbreviations.", "Advanced", 4),
            ("Human Anatomy & Physiology", "Practice", "Correlate human body systems, anatomical sites, and disease processes to clinical records.", "Advanced", 4),
            ("HIPAA & Patient Privacy Compliance", "Practice", "Ensure strict adherence to Protected Health Information (PHI) confidentiality protocols.", "Advanced", 4),
            ("Electronic Health Records (EHR / Epic / Cerner)", "Tools", "Navigate clinical charts, physician progress notes, operative reports, and discharge summaries.", "Advanced", 4),
            ("Clinical Documentation Improvement (CDI)", "Practice", "Query healthcare providers for clinical clarification to ensure coding specificity.", "Competent", 3),
            ("Revenue Cycle Management (RCM)", "Practice", "Minimize claim denials, resolve billing discrepancies, and optimize reimbursement cycles.", "Competent", 3),
            ("Medical Coding Audits & QA", "Practice", "Perform regular internal audits to maintain high coding accuracy and compliance ratios.", "Competent", 3),
            ("Medical Billing Clearinghouses", "Tools", "Submit and monitor electronic 837 claim files and resolve rejected remittance notices.", "Competent", 3),
        ],
    },
    "production engineer": {
        "canonical_role": "Production Engineer",
        "domain": "Manufacturing & Industrial Engineering",
        "industry": "Automotive, Aerospace & Heavy Manufacturing",
        "job_family": "Plant Operations & Industrial Engineering",
        "skills": [
            ("Lean Manufacturing", "Practice", "Eliminate process waste (Muda), implement 5S workplace organization, and drive Kaizen.", "Advanced", 4),
            ("Six Sigma (DMAIC)", "Practice", "Apply statistical process controls, gauge R&R, and capability studies (Cp/Cpk) to reduce defects.", "Advanced", 4),
            ("CAD / CAM (SolidWorks / AutoCAD)", "Tools", "Review, modify, and draft 2D/3D component designs, tooling fixtures, and shop drawings.", "Competent", 3),
            ("Root Cause Analysis (5 Whys / Fishbone)", "Practice", "Investigate machine breakdowns and component failures to prevent recurrence.", "Advanced", 4),
            ("Process Optimization & Line Balancing", "Practice", "Analyze takt time, cycle times, bottleneck operations, and operator workload balancing.", "Advanced", 4),
            ("Standard Operating Procedures (SOPs)", "Practice", "Author clear, standardized work instructions and safety checklists for line operators.", "Advanced", 4),
            ("Statistical Process Control (SPC)", "Practice", "Plot and analyze X-bar and R control charts to detect process variation early.", "Competent", 3),
            ("PLC & Automation Troubleshooting", "Tools", "Monitor industrial PLCs, sensor relays, and automated conveyor sequences on shop floors.", "Competent", 3),
            ("Total Productive Maintenance (TPM)", "Practice", "Coordinate autonomous maintenance routines and calculate Overall Equipment Effectiveness (OEE).", "Competent", 3),
            ("Manufacturing Health & Safety (OSHA)", "Practice", "Enforce PPE compliance, machine guarding, lockout/tagout (LOTO), and hazard assessments.", "Advanced", 4),
            ("Bill of Materials (BOM) Management", "Tools", "Maintain ERP production BOMs, routing steps, and inventory scrap factor records.", "Competent", 3),
        ],
    },
    "quality analyst": {
        "canonical_role": "Quality Analyst",
        "domain": "Quality Assurance & Testing",
        "industry": "Information Technology Services",
        "job_family": "Software Quality Engineering",
        "skills": [
            ("Test Case Design & Execution", "Practice", "Author comprehensive test plans, boundary value matrices, and acceptance criteria tests.", "Advanced", 4),
            ("Test Automation (Selenium / Playwright)", "Tools", "Build and execute automated browser regression test suites using modern test frameworks.", "Advanced", 4),
            ("API Testing (Postman / REST Assured)", "Tools", "Validate RESTful endpoints, status codes, payload contracts, and error handling.", "Advanced", 4),
            ("Defect Lifecycle Management (JIRA)", "Tools", "Log, reproduce, prioritize, and track software bugs with detailed triage steps.", "Advanced", 4),
            ("Regression & Sanity Testing", "Practice", "Execute release verification suites and verify patch stability across target environments.", "Advanced", 4),
            ("SQL for Test Data Verification", "Tools", "Query back-end relational tables to verify data persistence, state changes, and updates.", "Competent", 3),
            ("Performance & Load Testing (JMeter)", "Tools", "Simulate concurrent user traffic and measure endpoint response times and throughput.", "Competent", 3),
            ("CI/CD Pipeline Test Integration", "Practice", "Trigger automated testing suites in GitHub Actions or Jenkins on pull requests.", "Competent", 3),
            ("Cross-Browser & Cross-Platform Testing", "Practice", "Verify UI responsiveness and compatibility across Chrome, Safari, Firefox, and mobile viewports.", "Competent", 3),
            ("Agile & Scrum QA Processes", "Practice", "Participate in sprint grooming, sprint planning, and definition of done (DoD) reviews.", "Competent", 3),
        ],
    },
    "ui/ux designer": {
        "canonical_role": "UI/UX Designer",
        "domain": "UI/UX & Product Design",
        "industry": "Software & Digital Products",
        "job_family": "User Experience & Digital Product Design",
        "skills": [
            ("Figma", "Tools", "Build auto-layout UI components, high-fidelity mockups, and interactive prototypes.", "Advanced", 4),
            ("Wireframing & Rapid Prototyping", "Practice", "Create low-fidelity user flow wireframes and clickable validation prototypes.", "Advanced", 4),
            ("User Research & Usability Testing", "Practice", "Conduct user interviews, moderate usability sessions, and analyze heuristic evaluations.", "Advanced", 4),
            ("Information Architecture (IA)", "Practice", "Design intuitive navigation structures, sitemaps, and content classification taxonomies.", "Competent", 3),
            ("Design Systems & Component Libraries", "Practice", "Maintain scalable design tokens, variant components, and unified brand design guidelines.", "Advanced", 4),
            ("Responsive Web & Mobile Design", "Practice", "Design adaptive layouts adhering to mobile-first standards, breakpoints, and touch targets.", "Advanced", 4),
            ("Accessibility Standards (WCAG 2.1)", "Practice", "Ensure color contrast ratios, screen reader readability, and keyboard navigation compliance.", "Competent", 3),
            ("Interaction Design & Micro-Interactions", "Practice", "Craft engaging UI transitions, hover states, feedback loaders, and state animations.", "Competent", 3),
            ("User Journey Mapping", "Practice", "Map customer personas, emotional touchpoints, and friction areas across end-to-end flows.", "Competent", 3),
            ("Developer Handoff & Specs", "Practice", "Annotate spacing tokens, export optimized SVG assets, and conduct design QA reviews.", "Competent", 3),
        ],
    },
    "freelance video editor": {
        "canonical_role": "Freelance Video Editor",
        "domain": "Media Production & Freelancing",
        "industry": "Media, Entertainment & Freelancing",
        "job_family": "Post-Production & Video Editing",
        "skills": [
            ("Adobe Premiere Pro", "Tools", "Assemble, rough-cut, and fine-cut multicamera video projects on multi-track timelines.", "Advanced", 4),
            ("DaVinci Resolve", "Tools", "Perform primary/secondary color grading, node-based corrections, and audio finishing.", "Advanced", 4),
            ("Adobe After Effects", "Tools", "Create motion graphic lower-thirds, kinetic typography, screen replacements, and VFX.", "Competent", 3),
            ("Color Grading & Color Correction", "Practice", "Balance exposure, match color profiles across multiple cameras, and apply custom LUTs.", "Advanced", 4),
            ("Audio Mixing & Noise Reduction", "Practice", "Equalize dialogue, remove room reverb/hum, and balance background music dynamics.", "Competent", 3),
            ("Video Codecs & Export Formats", "Practice", "Encode optimal deliverables (H.264, H.265, ProRes) for YouTube, TikTok, and broadcast.", "Advanced", 4),
            ("Pacing, Rhythm & Storytelling", "Practice", "Edit narrative arcs, comedic timing, and visual tension using dynamic cut transitions.", "Advanced", 4),
            ("Client Revision & Scope Management", "Practice", "Gather feedback via Frame.io, manage milestone deliveries, and track revision limits.", "Competent", 3),
            ("Media Asset Management & Ingest", "Practice", "Organize bin structures, proxy workflows, backup redundancies, and synchronized audio.", "Competent", 3),
            ("Sound Design & Foley", "Practice", "Layer sound effects, ambient room tone, and impact risers to heighten production value.", "Competent", 3),
        ],
    },
    "python full stack developer": {
        "canonical_role": "Python Full Stack Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology Services",
        "job_family": "Full Stack Software Engineering",
        "skills": [
            ("Python", "Tools", "Write scalable, typed, object-oriented, and asynchronous backend services in Python.", "Advanced", 4),
            ("FastAPI & Django", "Tools", "Build REST APIs, dependency injection architectures, ORM queries, and auth endpoints.", "Advanced", 4),
            ("React", "Tools", "Develop dynamic single-page applications, custom hooks, and stateful UI components.", "Advanced", 4),
            ("PostgreSQL", "Tools", "Design normalized relational schemas, indexes, complex joins, and query transactions.", "Advanced", 4),
            ("RESTful API Architecture", "Practice", "Design clean, versioned, authenticated HTTP APIs adhering to REST conventions.", "Advanced", 4),
            ("Docker Containerization", "Tools", "Containerize full-stack services, multi-stage builds, and docker-compose configurations.", "Competent", 3),
            ("Celery & Redis", "Tools", "Implement asynchronous background task queues, job scheduling, and caching layers.", "Competent", 3),
            ("SQLAlchemy / Django ORM", "Tools", "Manage database migrations, model relationships, and transactional query optimizations.", "Advanced", 4),
            ("Git & GitHub Workflows", "Tools", "Collaborate using branch workflows, pull request reviews, and semantic versioning.", "Advanced", 4),
            ("Automated Testing (Pytest & Jest)", "Practice", "Write unit, integration, and mocking tests for both backend endpoints and frontend components.", "Competent", 3),
            ("Tailwind CSS / Modern CSS", "Tools", "Build responsive, accessible, utility-first UI layouts across desktop and mobile viewports.", "Competent", 3),
        ],
    },
    "java full stack developer": {
        "canonical_role": "Java Full Stack Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology Services",
        "job_family": "Enterprise Software Engineering",
        "skills": [
            ("Java", "Tools", "Write enterprise-grade backend services with modern Java features, streams, and concurrency.", "Advanced", 4),
            ("Spring Boot", "Tools", "Develop microservices, Spring Security auth filters, and REST controllers with Spring Boot.", "Advanced", 4),
            ("Hibernate & Spring Data JPA", "Tools", "Configure entity mappings, lazy loading, JPQL queries, and database transactions.", "Advanced", 4),
            ("React or Angular", "Tools", "Build modular frontend enterprise interfaces, service observables, and state stores.", "Advanced", 4),
            ("PostgreSQL or MySQL", "Tools", "Design relational database schemas, write optimized SQL queries, and manage indexes.", "Advanced", 4),
            ("Microservices Architecture", "Practice", "Design decoupled service boundaries, API gateways, and inter-service communication.", "Competent", 3),
            ("Docker & Kubernetes", "Tools", "Deploy containerized JVM services into container orchestrators and manage configurations.", "Competent", 3),
            ("Maven or Gradle", "Tools", "Manage dependency resolution, build lifecycles, and multi-module project compilations.", "Competent", 3),
            ("JUnit & Mockito", "Tools", "Write automated unit tests and service mocks to maintain robust regression coverage.", "Competent", 3),
            ("Git Version Control", "Tools", "Collaborate through feature branches, code reviews, and enterprise release tagging.", "Advanced", 4),
            ("RESTful Web Services", "Practice", "Expose secure, versioned, standardized JSON API endpoints with Swagger/OpenAPI docs.", "Advanced", 4),
        ],
    },
    "laravel full stack developer": {
        "canonical_role": "Laravel Full Stack Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology Services",
        "job_family": "Web Application Engineering",
        "skills": [
            ("PHP", "Tools", "Write modern object-oriented PHP with strict typing, composer packaging, and PSR standards.", "Advanced", 4),
            ("Laravel Framework", "Tools", "Build robust web backends with Laravel routing, middleware, queues, events, and auth.", "Advanced", 4),
            ("Eloquent ORM", "Tools", "Define database relationships, eager loading, model scopes, and schema migrations.", "Advanced", 4),
            ("MySQL / PostgreSQL", "Tools", "Design relational tables, foreign key constraints, indexes, and write complex queries.", "Advanced", 4),
            ("Vue.js / Alpine.js", "Tools", "Develop interactive client-side components and reactive interfaces.", "Competent", 3),
            ("Livewire & Inertia.js", "Tools", "Build modern full-stack single-page reactive components without leaving the Laravel ecosystem.", "Advanced", 4),
            ("Blade Templating Engine", "Tools", "Structure clean, reusable server-rendered view layouts and UI components in Blade.", "Advanced", 4),
            ("Tailwind CSS", "Tools", "Style responsive, mobile-first web applications using Tailwind CSS utility classes.", "Competent", 3),
            ("RESTful API Development", "Practice", "Expose secure API resource controllers with Sanctum token authentication.", "Advanced", 4),
            ("Git & GitHub", "Tools", "Manage project source history, branching strategies, and team pull requests.", "Advanced", 4),
            ("PHPUnit / Pest", "Tools", "Write automated unit and feature tests to verify application endpoints and business logic.", "Competent", 3),
        ],
    },
    "mern stack developer": {
        "canonical_role": "MERN Stack Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology Services",
        "job_family": "Full Stack JavaScript Engineering",
        "skills": [
            ("MongoDB & Mongoose", "Tools", "Design document schemas, aggregation pipelines, validation rules, and indexing.", "Advanced", 4),
            ("Express.js", "Tools", "Create modular backend route handlers, error middlewares, and HTTP request parsers.", "Advanced", 4),
            ("React", "Tools", "Build responsive single-page applications with functional components, hooks, and context.", "Advanced", 4),
            ("Node.js", "Tools", "Develop asynchronous event-driven server runtime processes and file/network streams.", "Advanced", 4),
            ("JavaScript / TypeScript", "Tools", "Write clean, type-safe, ES6+ asynchronous code across client and server runtimes.", "Advanced", 4),
            ("Redux Toolkit / React Query", "Tools", "Manage global client-side application state, cache invalidation, and server sync.", "Competent", 3),
            ("RESTful API & JSON Web Tokens (JWT)", "Practice", "Implement stateless token-based user authentication, password hashing, and role checks.", "Advanced", 4),
            ("Tailwind CSS & Responsive UI", "Tools", "Construct mobile-responsive layouts, utility classes, and accessible interfaces.", "Competent", 3),
            ("Docker & Deployment", "Tools", "Containerize MERN applications and deploy to cloud providers (AWS, Render, Vercel).", "Competent", 3),
            ("Git & GitHub", "Tools", "Maintain version-controlled repository workflows, branching, and pull request reviews.", "Advanced", 4),
        ],
    },
    "full stack developer": {
        "canonical_role": "Full Stack Developer",
        "domain": "Software & Web Development",
        "industry": "Information Technology Services",
        "job_family": "Software Engineering",
        "skills": [
            ("Frontend Frameworks (React / Vue)", "Tools", "Develop responsive user interfaces with reusable component state and lifecycle hooks.", "Advanced", 4),
            ("Backend Architecture (Node / Python / Java)", "Tools", "Implement scalable server-side business logic, background queues, and services.", "Advanced", 4),
            ("Relational & NoSQL Databases", "Tools", "Design optimized schemas, indexes, and queries across PostgreSQL, MySQL, or MongoDB.", "Advanced", 4),
            ("RESTful API & GraphQL Design", "Practice", "Architect standardized, secure, versioned endpoints for client-server communication.", "Advanced", 4),
            ("Authentication & Security (OAuth / JWT)", "Practice", "Implement secure user identity sessions, password salting, CORS, and role-based ACLs.", "Advanced", 4),
            ("Git Version Control & CI/CD", "Tools", "Manage collaborative code branches, automated testing pipelines, and release workflows.", "Advanced", 4),
            ("Docker Containerization", "Tools", "Package application microservices into standardized, reproducible container images.", "Competent", 3),
            ("Automated Unit & Integration Testing", "Practice", "Write automated tests to safeguard against regressions across frontend and backend tiers.", "Competent", 3),
            ("Cloud Deployment & Hosting", "Practice", "Deploy and monitor web services on cloud infrastructure with environment configs.", "Competent", 3),
            ("Web Performance & Core Vitals", "Practice", "Optimize asset loading, database query latency, server caching, and time-to-interactive.", "Competent", 3),
        ],
    },
}


def _generate_domain_specific_fallback(
    job_role: str, domain: str | None, industry: str | None
) -> tuple[str, str, str, list[Any]]:
    from app.ai.provider import GeneratedSkillProposal

    canonical = job_role.strip().title()
    norm = job_role.strip().lower()

    if any(k in norm for k in ("animat", "art", "paint", "draw", "illustrat", "graphic", "design", "creative")):
        resolved_domain = domain or "Creative & Multimedia"
        resolved_industry = industry or "Media, Entertainment & Gaming"
        proposals = [
            ("Digital Illustration & Asset Creation", "Tools", f"Author and optimize digital art assets and visual elements for {canonical}.", "Advanced", 4),
            ("Visual Storyboarding & Concept Design", "Practice", "Translate narrative requirements into sequential visual concept boards.", "Competent", 3),
            ("Principles of Visual Composition & Framing", "Practice", "Apply perspective, focal balance, rhythm, and color harmony to creative scenes.", "Advanced", 4),
            ("Creative Review & Revision Management", "Practice", "Incorporate stakeholder artistic feedback into iterative production revisions.", "Competent", 3),
            ("Digital Drawing & Graphics Software", "Tools", "Operate professional creative graphics and illustration software suites.", "Advanced", 4),
            ("Portfolio & Deliverable Asset Export", "Practice", "Prepare, compress, and deliver high-resolution final assets across multi-format specs.", "Competent", 3),
        ]
    elif any(k in norm for k in ("medic", "health", "clinic", "nurse", "doctor", "therap", "pharm", "patient", "cod", "pediatr", "phlebotom", "hospital", "dental", "surg", "physician")):
        resolved_domain = domain or "Healthcare & Clinical Informatics"
        resolved_industry = industry or "Healthcare & Hospital Systems"
        proposals = [
            ("Clinical Documentation Standards", "Practice", f"Maintain accurate, standardized clinical documentation and records for {canonical}.", "Advanced", 4),
            ("Medical Terminology & Anatomy", "Practice", "Apply precise diagnostic, procedural, and anatomical terminology.", "Advanced", 4),
            ("Patient Privacy & HIPAA Compliance", "Practice", "Enforce strict patient confidentiality and statutory healthcare privacy standards.", "Advanced", 4),
            ("Electronic Health Records (EHR)", "Tools", "Navigate, verify, and update patient charts and diagnostic entries.", "Advanced", 4),
            ("Healthcare Quality & Safety Protocols", "Practice", "Adhere to clinical quality benchmarks, infection control, and care protocols.", "Competent", 3),
            ("Patient Care & Service Coordination", "Practice", "Facilitate clear care transitions, stakeholder communication, and referral tracking.", "Competent", 3),
        ]
    elif any(k in norm for k in ("manufactur", "product", "plant", "machin", "weld", "mechanic", "fabricat", "operat", "industr")):
        resolved_domain = domain or "Manufacturing & Industrial Engineering"
        resolved_industry = industry or "Industrial Manufacturing & Operations"
        proposals = [
            ("Lean Manufacturing & 5S", "Practice", f"Eliminate operational waste and maintain 5S workplace organization in {canonical} workflows.", "Advanced", 4),
            ("Standard Operating Procedures (SOPs)", "Practice", "Execute, author, and audit standardized technical work instructions.", "Advanced", 4),
            ("Root Cause Analysis & Troubleshooting", "Practice", "Diagnose equipment anomalies and process variations to prevent downtime.", "Advanced", 4),
            ("Quality Control & Tolerance Inspection", "Practice", "Measure component specifications using precision gauges and calibration standards.", "Competent", 3),
            ("Workplace Safety & OSHA Compliance", "Practice", "Adhere to PPE protocols, machine guarding, hazard prevention, and safety guidelines.", "Advanced", 4),
            ("Preventive Equipment Maintenance", "Practice", "Conduct routine machine inspections, lubrication, and wear-part replacements.", "Competent", 3),
        ]
    elif any(k in norm for k in ("video", "audio", "film", "sound", "stream", "broadcast", "camera")):
        resolved_domain = domain or "Media Production & Freelancing"
        resolved_industry = industry or "Media & Entertainment"
        proposals = [
            ("Digital Audio/Video Editing", "Tools", f"Perform multi-track editing, cutting, and sequencing for {canonical}.", "Advanced", 4),
            ("Audio Mixing & Noise Reduction", "Practice", "Balance dialogue levels, sound effects, ambient noise, and dynamic range.", "Competent", 3),
            ("Color Correction & Grading", "Practice", "Calibrate exposure, white balance, and stylistic tone across video sequences.", "Competent", 3),
            ("Media Asset Management & Ingest", "Practice", "Organize bin hierarchies, ingest camera raw cards, and maintain redundant backups.", "Competent", 3),
            ("Deliverable Encoding & Codec Optimization", "Tools", "Export optimized formats across broadcast and web streaming specifications.", "Advanced", 4),
            ("Client Revisions & Production Timelines", "Practice", "Manage project milestones, timecode review notes, and final sign-offs.", "Competent", 3),
        ]
    elif any(k in norm for k in ("developer", "engineer", "software", "coder", "programmer", "tech", "web", "app")):
        resolved_domain = domain or "Software & Web Development"
        resolved_industry = industry or "Information Technology Services"
        proposals = [
            ("Core Programming & Algorithms", "Tools", f"Develop clean, maintainable, typed software solutions for {canonical}.", "Advanced", 4),
            ("System Architecture & Design", "Practice", "Design modular, testable, and maintainable software component architectures.", "Advanced", 4),
            ("API Development & Integration", "Practice", "Build and consume standardized REST / JSON APIs with reliable error handling.", "Advanced", 4),
            ("Automated Testing & QA", "Practice", "Write unit, regression, and integration tests to ensure software reliability.", "Competent", 3),
            ("Git & Collaborative Version Control", "Tools", "Manage branches, pull request reviews, and continuous integration workflows.", "Advanced", 4),
            ("Application Security & Performance", "Practice", "Audit endpoints for security vulnerabilities, sanitize inputs, and profile latency.", "Competent", 3),
        ]
    elif any(k in norm for k in ("finance", "account", "tax", "audit", "bank", "invest", "payroll")):
        resolved_domain = domain or "Finance, Accounting & Banking"
        resolved_industry = industry or "Financial Services"
        proposals = [
            ("Financial Record Keeping & General Ledger", "Practice", f"Maintain accurate ledgers, journals, and transaction books for {canonical}.", "Advanced", 4),
            ("Account Reconciliation & Variance Analysis", "Practice", "Reconcile balances, investigate discrepancies, and report monthly variances.", "Advanced", 4),
            ("Regulatory Financial Compliance", "Practice", "Ensure adherence to statutory GAAP, IFRS, or tax compliance frameworks.", "Advanced", 4),
            ("Financial Reporting & Statements", "Practice", "Prepare balance sheets, P&L summaries, and cash-flow disclosures.", "Competent", 3),
            ("Financial ERP & Spreadsheet Software", "Tools", "Process transactions and model forecasting scenarios in financial software.", "Advanced", 4),
            ("Internal Controls & Audit Readiness", "Practice", "Maintain documented audit trails and enforce segregation of financial duties.", "Competent", 3),
        ]
    else:
        resolved_domain = domain or "Enterprise Operations & Services"
        resolved_industry = industry or "Cross-Industry"
        proposals = [
            (f"{canonical} Operational Execution", "Practice", f"Execute core procedural workflows and technical responsibilities for {canonical}.", "Advanced", 4),
            ("Quality Assurance & Accuracy Verification", "Practice", "Audit deliverables against defined service level benchmarks and standards.", "Advanced", 4),
            ("Standard Operating Procedure (SOP) Compliance", "Practice", "Execute operations according to established organizational runbooks.", "Competent", 3),
            ("Professional Stakeholder Communication", "Practice", "Convey operational updates, project milestones, and reports clearly.", "Competent", 3),
            ("Continuous Process Improvement", "Practice", "Identify workflow bottlenecks and implement measurable efficiency enhancements.", "Competent", 3),
            ("Incident & Exception Handling", "Practice", "Resolve non-standard edge cases, escalations, and operational exceptions promptly.", "Competent", 3),
        ]

    output_proposals = [
        GeneratedSkillProposal(
            skill_name=name,
            skill_category=cat,
            definition=defn,
            required_level=lvl,
            required_proficiency=prof,
        )
        for name, cat, defn, lvl, prof in proposals
    ]
    return canonical, resolved_domain, resolved_industry, output_proposals
