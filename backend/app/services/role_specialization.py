"""Role Specialization Engine: maps umbrella/broad roles into concrete, unmixed technology stacks and sub-specializations."""

from __future__ import annotations

from typing import Any

ROLE_SPECIALIZATION_MAP: dict[str, dict[str, Any]] = {
    "full stack developer": {
        "umbrella_title": "Full Stack Developer",
        "description": "Full Stack roles require distinct frontend and backend technology ecosystems. Choose a specialized stack for exact, unmixed skills.",
        "specializations": [
            {
                "role_name": "Python Full Stack Developer",
                "stack_name": "Python + React / Django",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["Python", "FastAPI / Django", "React", "PostgreSQL", "Docker", "RESTful APIs"],
                "badge": "Popular",
            },
            {
                "role_name": "Java Full Stack Developer",
                "stack_name": "Java + Spring Boot + React / Angular",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["Java", "Spring Boot", "Hibernate / JPA", "React / Angular", "PostgreSQL / MySQL", "Microservices"],
                "badge": "Enterprise Standard",
            },
            {
                "role_name": "MERN Stack Developer",
                "stack_name": "MongoDB + Express + React + Node.js",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["MongoDB", "Express.js", "React", "Node.js", "Redux", "RESTful APIs"],
                "badge": "Modern Web",
            },
            {
                "role_name": "Laravel Full Stack Developer",
                "stack_name": "PHP + Laravel + Vue.js / Livewire",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["PHP", "Laravel", "MySQL", "Vue.js", "Eloquent ORM", "Blade"],
                "badge": "Rapid Web Apps",
            },
            {
                "role_name": "MEAN Stack Developer",
                "stack_name": "MongoDB + Express + Angular + Node.js",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["MongoDB", "Express.js", "Angular", "Node.js", "TypeScript", "RxJS"],
                "badge": "Enterprise Frontend",
            },
            {
                "role_name": ".NET Full Stack Developer",
                "stack_name": "C# + ASP.NET Core + React / Angular",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "key_technologies": ["C#", "ASP.NET Core", "Entity Framework", "SQL Server", "React / Angular", "Azure"],
                "badge": "Corporate Cloud",
            },
        ],
    },
    "animator": {
        "umbrella_title": "Animator",
        "description": "Animation encompasses distinct digital art pipelines across 2D frame-by-frame, 3D CGI, and motion design.",
        "specializations": [
            {
                "role_name": "2D Animator",
                "stack_name": "2D Digital Animation Pipeline",
                "domain": "Creative & Multimedia",
                "industry": "Media, Entertainment & Gaming",
                "key_technologies": ["Toon Boom Harmony", "Adobe Animate", "Storyboarding", "Keyframe Animation", "Character Rigging", "Principles of Animation"],
                "badge": "Traditional & Digital 2D",
            },
            {
                "role_name": "3D Animator",
                "stack_name": "3D CGI & Character Animation",
                "domain": "Creative & Multimedia",
                "industry": "Media, Entertainment & Gaming",
                "key_technologies": ["Autodesk Maya", "Blender", "3D Rigging", "Motion Capture (Mocap)", "Keyframe Timing", "Arnold / V-Ray"],
                "badge": "Feature Films & Games",
            },
            {
                "role_name": "Motion Graphics Designer",
                "stack_name": "Broadcast & Commercial Motion Graphics",
                "domain": "Creative & Multimedia",
                "industry": "Advertising, Marketing & Broadcasting",
                "key_technologies": ["Adobe After Effects", "Cinema 4D", "Adobe Premiere Pro", "Typography Animation", "Visual Effects"],
                "badge": "Branding & Media",
            },
        ],
    },
    "ai engineer": {
        "umbrella_title": "AI & Machine Learning",
        "description": "AI roles diverge between deep learning research, MLOps infrastructure, and generative AI / LLM application engineering.",
        "specializations": [
            {
                "role_name": "AI Engineer",
                "stack_name": "Generative AI & LLM Systems",
                "domain": "Artificial Intelligence & Data Science",
                "industry": "Information Technology Services",
                "key_technologies": ["Python", "PyTorch", "LLM Fine-Tuning", "RAG Architecture", "Vector Databases", "Prompt Engineering"],
                "badge": "Generative AI",
            },
            {
                "role_name": "Machine Learning Engineer",
                "stack_name": "MLOps & Predictive Modeling",
                "domain": "Artificial Intelligence & Data Science",
                "industry": "Information Technology Services",
                "key_technologies": ["Python", "Scikit-Learn", "TensorFlow / PyTorch", "Feature Engineering", "MLOps", "Model Serving"],
                "badge": "Production ML",
            },
            {
                "role_name": "Data Analyst",
                "stack_name": "BI & Analytics",
                "domain": "Artificial Intelligence & Data Science",
                "industry": "Cross-Industry",
                "key_technologies": ["SQL", "Python / Pandas", "Tableau", "Power BI", "Exploratory Data Analysis", "Business Metrics"],
                "badge": "Business Intelligence",
            },
        ],
    },
    "video editor": {
        "umbrella_title": "Video Editor",
        "description": "Video production spans narrative film, commercial post-production, and independent freelance workflows.",
        "specializations": [
            {
                "role_name": "Freelance Video Editor",
                "stack_name": "Commercial & Digital Video Production",
                "domain": "Creative & Multimedia",
                "industry": "Media, Entertainment & Freelancing",
                "key_technologies": ["Adobe Premiere Pro", "DaVinci Resolve", "Adobe After Effects", "Color Grading", "Audio Mixing", "Client Delivery"],
                "badge": "High Demand",
            },
            {
                "role_name": "Colorist / Finishing Artist",
                "stack_name": "Color Grading & High-End Mastering",
                "domain": "Creative & Multimedia",
                "industry": "Film & Television Production",
                "key_technologies": ["DaVinci Resolve", "Color Science (ACES/LUTs)", "HDR Mastering", "Monitor Calibration", "Noise Reduction"],
                "badge": "Post-Production",
            },
        ],
    },
    "python developer": {
        "umbrella_title": "Python Developer",
        "description": "Python spans backend engineering, test automation, and machine learning. Choose the exact specialization reflecting your day-to-day responsibilities.",
        "specializations": [
            {
                "role_name": "Python Backend Developer",
                "stack_name": "FastAPI / Django + PostgreSQL + Docker",
                "domain": "Software & Web Development",
                "industry": "Information Technology Services",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Python Backend Developer",
                "aliases": ["Backend Python Developer", "Python API Engineer", "Server-Side Python Developer"],
                "shared_foundation": ["Python Language & OOP", "SQL Queries", "Git Version Control"],
                "role_specific_skills": [
                    "FastAPI / Django Web Frameworks",
                    "PostgreSQL Database Architecture & Query Optimization",
                    "Docker Containerization & Microservices",
                    "Asynchronous Concurrency (AsyncIO)",
                    "RESTful & gRPC API Design",
                    "Redis Caching & Celery Task Queues",
                ],
                "key_technologies": [
                    "Python", "FastAPI", "Django", "PostgreSQL", "Docker", "AsyncIO", "Redis", "pytest"
                ],
                "responsibilities": [
                    "Design, build, and maintain robust, high-concurrency server-side APIs and services.",
                    "Architect relational database schemas, optimize slow queries, and ensure data integrity.",
                    "Implement asynchronous worker queues, distributed caching, and microservice communication.",
                    "Containerize application services and establish continuous deployment pipelines."
                ],
                "badge": "Backend Core",
            },
            {
                "role_name": "Python Automation Engineer",
                "stack_name": "Pytest + Playwright / Selenium + CI/CD",
                "domain": "Quality Assurance & Test Automation",
                "industry": "Software & Technology Services",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Python Automation Engineer",
                "aliases": ["Python SDET", "Test Automation Engineer (Python)", "QA Automation Engineer"],
                "shared_foundation": ["Python Language & OOP", "SQL Queries", "Git Version Control"],
                "role_specific_skills": [
                    "Pytest Framework Architecture & Plugin Design",
                    "Browser Automation (Playwright / Selenium)",
                    "API Contract & Integration Testing",
                    "CI/CD Pipeline Quality Gates (GitHub Actions / Jenkins)",
                    "Test Data Fixtures, Mocking & Parametrization",
                    "Performance & Load Testing (Locust)",
                ],
                "key_technologies": [
                    "Python", "pytest", "Playwright", "Selenium", "Requests", "Locust", "Docker", "Git"
                ],
                "responsibilities": [
                    "Architect and maintain scalable automated regression and end-to-end test suites.",
                    "Design reusable test fixtures, synthetic test data generators, and mock service layers.",
                    "Integrate test executions into CI/CD pipelines as non-blocking or blocking quality gates.",
                    "Analyze test failure trends, isolate application defects, and verify bug remediations."
                ],
                "badge": "QA Automation",
            },
            {
                "role_name": "Python AI/ML Engineer",
                "stack_name": "PyTorch + Scikit-Learn + Pandas + MLOps",
                "domain": "Data Science & Artificial Intelligence",
                "industry": "AI, Analytics & Machine Learning",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Python AI/ML Engineer",
                "aliases": ["Machine Learning Engineer (Python)", "AI Engineer", "MLOps Engineer"],
                "shared_foundation": ["Python Language & OOP", "SQL Queries", "Git Version Control"],
                "role_specific_skills": [
                    "Deep Learning Frameworks (PyTorch / TensorFlow)",
                    "Tabular & Numerical Data Preprocessing (Pandas / NumPy)",
                    "Model Training, Validation & Evaluation (Scikit-Learn)",
                    "Vector Databases & Retrieval-Augmented Generation (RAG)",
                    "MLOps Pipeline Orchestration & Model Serving (MLflow / Triton)",
                    "Feature Engineering & Dimensionality Reduction",
                ],
                "key_technologies": [
                    "Python", "PyTorch", "Scikit-Learn", "Pandas", "NumPy", "Hugging Face", "Vector DBs", "Docker"
                ],
                "responsibilities": [
                    "Design, train, evaluate, and fine-tune predictive and generative machine learning models.",
                    "Preprocess, clean, and engineer features from massive structured and unstructured datasets.",
                    "Implement vector search indexing, embeddings, and retrieval-augmented generation systems.",
                    "Deploy low-latency model inference endpoints and monitor production model drift."
                ],
                "badge": "AI & Machine Learning",
            },
        ],
    },
    "food officer": {
        "umbrella_title": "Food Officer",
        "description": "Food Officer roles span distinct disciplines across statutory safety inspection, laboratory QC, plant manufacturing, NPD food technology, and agricultural procurement.",
        "specializations": [
            {
                "role_name": "Food Safety Officer",
                "stack_name": "Inspection & Regulatory Compliance",
                "domain": "Food Regulatory & Compliance",
                "industry": "Food Safety & Quality Assurance",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Food Safety Officer",
                "aliases": ["Food Safety Inspector", "FSO", "Food Inspector", "Food Safety Auditor"],
                "shared_foundation": ["Food Safety Fundamentals", "Sanitation Standards", "Regulatory Documentation"],
                "role_specific_skills": [
                    "HACCP & Critical Control Point (CCP) Management",
                    "Food Law & Statutory Regulatory Compliance",
                    "Sanitation SOPs & Hygiene Auditing",
                    "Allergen Control & Cross-Contamination Prevention",
                    "Food Traceability & Product Recall Operations",
                    "Audit Documentation & Non-Conformance Reporting",
                ],
                "key_technologies": ["HACCP", "ISO 22000", "FSSAI FoSCoS", "FDA FSMA", "ATP Swab Systems", "LIMS"],
                "responsibilities": [
                    "Conduct statutory food safety inspections across processing and handling facilities.",
                    "Validate and verify Critical Control Points in plant HACCP plans.",
                    "Audit compliance against national and international food standards (FSSAI, FDA, ISO 22000).",
                    "Manage non-conformance improvement notices, CAPA reviews, and product recalls.",
                ],
                "badge": "Regulatory & Inspection",
            },
            {
                "role_name": "Food Quality Control Officer",
                "stack_name": "Manufacturing & QA",
                "domain": "Food Safety & Quality Assurance",
                "industry": "Food Processing & Manufacturing",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Food Quality Control Officer",
                "aliases": ["Food QC Officer", "FQCO", "Food QA Officer", "Food Laboratory Analyst"],
                "shared_foundation": ["Food Safety Fundamentals", "Sanitation Standards", "Regulatory Documentation"],
                "role_specific_skills": [
                    "Microbiological & Chemical Food Testing",
                    "Good Manufacturing Practices (GMP) & GLP Enforcement",
                    "Statistical Process Control (SPC) & Quality Metrics",
                    "Sensory Evaluation & Organoleptic Testing",
                    "Laboratory Information Management Systems (LIMS)",
                ],
                "key_technologies": ["LIMS", "Spectrophotometer", "Digital Refractometer", "Moisture Analyzer", "pH Meter", "SPC"],
                "responsibilities": [
                    "Execute analytical laboratory testing (microbiology, proximate chemistry, moisture, pH).",
                    "Enforce Good Manufacturing Practices (GMP) and Good Laboratory Practices (GLP).",
                    "Run Statistical Process Control (SPC) charting on critical in-line quality parameters.",
                    "Moderate sensory evaluation panels and disposition quarantined out-of-spec batches.",
                ],
                "badge": "Manufacturing & QA",
            },
            {
                "role_name": "Food Production Officer",
                "stack_name": "Manufacturing Operations",
                "domain": "Manufacturing & Production",
                "industry": "Food Processing & Manufacturing",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Food Production Officer",
                "aliases": ["Food Plant Officer", "FPO", "Food Manufacturing Officer", "Production Supervisor"],
                "shared_foundation": ["Food Safety Fundamentals", "Sanitation Standards", "Regulatory Documentation"],
                "role_specific_skills": [
                    "Food Processing Line Operations",
                    "Thermal Processing & Commercial Sterilization",
                    "Overall Equipment Effectiveness (OEE) & Yield Optimization",
                    "Food Packaging & Aseptic Sealing Technology",
                    "Clean-In-Place (CIP) & Sanitation Systems",
                ],
                "key_technologies": ["SCADA", "PLC HMI", "Industrial Retorts", "Pasteurizers", "Aseptic Fillers", "SAP PP"],
                "responsibilities": [
                    "Direct daily food processing lines, shift schedules, and batch manufacturing integrity.",
                    "Monitor continuous thermal sterilization parameters (pasteurizers, retorts, HTST/UHT).",
                    "Drive Overall Equipment Effectiveness (OEE) and eliminate production yield losses.",
                    "Coordinate automated Clean-In-Place (CIP) and packaging line changeovers.",
                ],
                "badge": "Manufacturing Operations",
            },
            {
                "role_name": "Food Technology Officer",
                "stack_name": "Processing & Product Development",
                "domain": "Agriculture & Food Technology",
                "industry": "Food Processing & Manufacturing",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Food Technology Officer",
                "aliases": ["Food Technologist", "FTO", "Food NPD Officer", "Food Formulation Scientist"],
                "shared_foundation": ["Food Safety Fundamentals", "Sanitation Standards", "Regulatory Documentation"],
                "role_specific_skills": [
                    "New Product Development (NPD) & Recipe Formulation",
                    "Food Chemistry & Ingredient Functionality",
                    "Shelf-Life Studies & Accelerated Stability Testing",
                    "Nutritional Analysis & FOPNL Labelling Formulation",
                    "Pilot Plant Scaling & Technology Transfer",
                ],
                "key_technologies": ["Genesis R&D", "Texture Profile Analyzer", "Pilot Plant Extruder", "Spray Dryer", "Aw Meter"],
                "responsibilities": [
                    "Formulate novel food and beverage recipes from benchtop through commercial production.",
                    "Optimize ingredient functionality (hydrocolloids, clean-label starches, plant proteins).",
                    "Conduct accelerated shelf-life studies and kinetic stability modeling.",
                    "Author Technology Transfer Dossiers and scale pilot plant trials to factory floor.",
                ],
                "badge": "Processing & Product Dev",
            },
            {
                "role_name": "Food Procurement Officer",
                "stack_name": "Supply Chain",
                "domain": "Supply Chain & Logistics",
                "industry": "FMCG & Consumer Goods",
                "career_level": "Mid to Senior Level",
                "canonical_name": "Food Procurement Officer",
                "aliases": ["Food Buyer", "FPRO", "Agricultural Sourcing Officer", "Perishable Procurement Specialist"],
                "shared_foundation": ["Food Safety Fundamentals", "Sanitation Standards", "Regulatory Documentation"],
                "role_specific_skills": [
                    "Agricultural Commodity Sourcing & Market Intelligence",
                    "Cold Chain Logistics & Temperature Monitoring",
                    "Supplier Quality Auditing & Packhouse Standards",
                    "Perishable Inventory Management & FEFO Rotation",
                    "Vendor Contract Negotiation & Cost Optimization",
                ],
                "key_technologies": ["SAP MM / SCM", "Cold Chain IoT Dataloggers", "Commodity Exchange Feeds", "Ariba"],
                "responsibilities": [
                    "Source agricultural commodities, perishable produce, and packaging materials.",
                    "Negotiate purchase contracts, monitor commodity price trends, and hedge risks.",
                    "Oversee temperature-controlled cold chain logistics from farm to factory intake.",
                    "Audit agricultural vendor packhouses and enforce FEFO perishable inventory rotation.",
                ],
                "badge": "Supply Chain",
            },
        ],
    },
}

# Aliases to map queries to umbrella specs
_ALIAS_TO_UMBRELLA: dict[str, str] = {
    "food officer": "food officer",
    "food officers": "food officer",
    "full stack": "full stack developer",
    "fullstack": "full stack developer",
    "full-stack": "full stack developer",
    "full stack dev": "full stack developer",
    "full stack engineer": "full stack developer",
    "fullstack developer": "full stack developer",
    "fullstack dev": "full stack developer",
    "fullstack engineer": "full stack developer",
    "animator": "animator",
    "animation": "animator",
    "2d animation": "animator",
    "3d animation": "animator",
    "ai": "ai engineer",
    "artificial intelligence": "ai engineer",
    "ml": "ai engineer",
    "machine learning": "ai engineer",
    "video editing": "video editor",
    "video editor": "video editor",
    "freelance video editor": "video editor",
    "python": "python developer",
    "python developer": "python developer",
    "python dev": "python developer",
    "python engineer": "python developer",
    "python programmer": "python developer",
}


def get_role_specializations(role_query: str) -> dict[str, Any] | None:
    """Return specializations if role_query matches an umbrella/broad role."""
    norm = role_query.strip().lower()
    umbrella_key = _ALIAS_TO_UMBRELLA.get(norm)
    if not umbrella_key:
        for alias, ukey in _ALIAS_TO_UMBRELLA.items():
            if alias in norm:
                umbrella_key = ukey
                break
    if umbrella_key and umbrella_key in ROLE_SPECIALIZATION_MAP:
        return ROLE_SPECIALIZATION_MAP[umbrella_key]
    return None


def is_broad_role(role_query: str) -> bool:
    """Check if query is a broad role needing specialization suggestions."""
    return get_role_specializations(role_query) is not None


def compare_role_specializations(role_a_name: str, role_b_name: str) -> dict[str, Any]:
    """Compare two specializations to demonstrate shared foundation vs distinct advanced capabilities."""
    specs_flat: dict[str, dict[str, Any]] = {}
    for group in ROLE_SPECIALIZATION_MAP.values():
        for s in group.get("specializations", []):
            specs_flat[s["role_name"].lower()] = s

    spec_a = specs_flat.get(role_a_name.lower())
    spec_b = specs_flat.get(role_b_name.lower())

    if not spec_a or not spec_b:
        raise ValueError(f"One or both roles not found in specialization matrix: '{role_a_name}', '{role_b_name}'")

    shared_tech = [t for t in spec_a.get("shared_foundation", []) if t in spec_b.get("shared_foundation", [])]
    unique_a = [s for s in spec_a.get("role_specific_skills", []) if s not in spec_b.get("role_specific_skills", [])]
    unique_b = [s for s in spec_b.get("role_specific_skills", []) if s not in spec_a.get("role_specific_skills", [])]

    return {
        "role_a": {
            "name": spec_a["role_name"],
            "stack": spec_a.get("stack_name"),
            "domain": spec_a.get("domain"),
            "responsibilities": spec_a.get("responsibilities", []),
            "unique_skills": unique_a,
        },
        "role_b": {
            "name": spec_b["role_name"],
            "stack": spec_b.get("stack_name"),
            "domain": spec_b.get("domain"),
            "responsibilities": spec_b.get("responsibilities", []),
            "unique_skills": unique_b,
        },
        "shared_foundation_skills": shared_tech,
        "is_unmixed": len(set(unique_a).intersection(set(unique_b))) == 0,
    }


