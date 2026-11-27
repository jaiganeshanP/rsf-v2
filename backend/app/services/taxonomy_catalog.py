from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import TaxonomyDomain, TaxonomyRole, TaxonomyTechStack
from app.services.validator import resolve_proficiency


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "item"


def _sk(
    name: str,
    category: str,
    group: str,
    req: str = "Mandatory",
    prof: int = 3,
    definition: str | None = None,
) -> dict[str, Any]:
    return {
        "skill_name": name,
        "skill_category": category,
        "skill_group": group,
        "requirement_type": req,
        "base_proficiency": prof,
        "definition": definition or f"Apply {name} in production {category.lower()} workflows.",
    }


# Configurable master catalog covering all 18 major IT domains, roles, and technology stacks.
# Stored in DB (taxonomy_domains / taxonomy_roles / taxonomy_tech_stacks) and extensible by Super Admin.
_SEED_TAXONOMY: tuple[dict[str, Any], ...] = (
    {
        "name": "Software Development",
        "description": "Core application engineering, algorithms, OOP, and backend/desktop software.",
        "roles": [
            {
                "name": "Software Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Java Enterprise",
                        "skills": [
                            _sk("Java", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Spring Boot", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("OOP", "Software Engineering", "Domain", "Mandatory", 4),
                            _sk("Data Structures", "Software Engineering", "Domain", "Mandatory", 3),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 3),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                            _sk("Docker", "Cloud & DevOps", "Platform", "Preferred", 3),
                        ],
                    },
                    {
                        "name": "Python Application",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("FastAPI", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("REST API Design", "Software Engineering", "Domain", "Mandatory", 4),
                            _sk("PostgreSQL", "Databases", "Database", "Mandatory", 3),
                            _sk("Automated Testing", "Testing & Quality", "Tool", "Mandatory", 3),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Full Stack Development",
        "description": "End-to-end web application development across frontend, backend APIs, and databases.",
        "roles": [
            {
                "name": "Full Stack Developer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Java Full Stack",
                        "skills": [
                            _sk("Java", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Spring Boot", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Hibernate / JPA", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("React", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("Angular", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 4),
                            _sk("REST API Design", "Software Engineering", "Domain", "Mandatory", 4),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "Python Full Stack",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Django", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Flask", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("FastAPI", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("React", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("PostgreSQL", "Databases", "Database", "Mandatory", 3),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "PHP Full Stack",
                        "skills": [
                            _sk("PHP", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Laravel", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("MySQL", "Databases", "Database", "Mandatory", 4),
                            _sk("JavaScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("HTML5 & CSS3", "Frontend Engineering", "Language", "Mandatory", 3),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "MERN Stack",
                        "skills": [
                            _sk("MongoDB", "Databases", "Database", "Mandatory", 4),
                            _sk("Express.js", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("React", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Node.js", "Platforms & Runtimes", "Platform", "Mandatory", 4),
                            _sk("JavaScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Preferred", 3),
                            _sk("Git", "Developer Tools", "Tool", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "MEAN Stack",
                        "skills": [
                            _sk("MongoDB", "Databases", "Database", "Mandatory", 4),
                            _sk("Express.js", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Angular", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Node.js", "Platforms & Runtimes", "Platform", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("RxJS", "Frameworks & Libraries", "Framework", "Preferred", 3),
                        ],
                    },
                    {
                        "name": ".NET Full Stack",
                        "skills": [
                            _sk("C#", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("ASP.NET Core", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Angular", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("React", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("SQL Server", "Databases", "Database", "Mandatory", 4),
                            _sk("Azure", "Cloud Platforms", "Platform", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Frontend Development",
        "description": "Client-side web architecture, UI frameworks, accessibility, and browser performance.",
        "roles": [
            {
                "name": "Frontend Developer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "React & Next.js",
                        "skills": [
                            _sk("React", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Next.js", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Tailwind CSS", "Frontend Engineering", "Framework", "Preferred", 3),
                            _sk("Web Accessibility (WCAG)", "Frontend Engineering", "Domain", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "Angular Enterprise",
                        "skills": [
                            _sk("Angular", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("RxJS", "Frameworks & Libraries", "Framework", "Mandatory", 3),
                            _sk("HTML5 & CSS3", "Frontend Engineering", "Language", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Backend Development",
        "description": "Scalable APIs, microservices, distributed data persistence, and server-side systems.",
        "roles": [
            {
                "name": "Backend Developer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Java Spring Boot",
                        "skills": [
                            _sk("Java", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Spring Boot", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Microservices Architecture", "Software Engineering", "Domain", "Mandatory", 4),
                            _sk("REST API Design", "Software Engineering", "Domain", "Mandatory", 4),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 4),
                        ],
                    },
                    {
                        "name": "Node.js & TypeScript",
                        "skills": [
                            _sk("Node.js", "Platforms & Runtimes", "Platform", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Express.js", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("PostgreSQL", "Databases", "Database", "Mandatory", 3),
                            _sk("Redis", "Databases", "Database", "Preferred", 3),
                        ],
                    },
                    {
                        "name": "Python FastAPI / Django",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("FastAPI", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Django", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("PostgreSQL", "Databases", "Database", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Mobile Application Development",
        "description": "Native and cross-platform iOS/Android mobile engineering.",
        "roles": [
            {
                "name": "Mobile App Developer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Flutter",
                        "skills": [
                            _sk("Flutter", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Dart", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("REST API Design", "Software Engineering", "Domain", "Mandatory", 3),
                            _sk("Firebase", "Cloud Platforms", "Platform", "Preferred", 3),
                        ],
                    },
                    {
                        "name": "React Native",
                        "skills": [
                            _sk("React Native", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("React", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                        ],
                    },
                    {
                        "name": "Android Kotlin / iOS Swift",
                        "skills": [
                            _sk("Kotlin", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Swift", "Programming & Query Languages", "Language", "Preferred", 4),
                            _sk("Mobile UI Architecture", "Mobile Engineering", "Domain", "Mandatory", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Data Analytics",
        "description": "Business intelligence, SQL analytics, reporting dashboards, and KPI tracking.",
        "roles": [
            {
                "name": "Data Analyst",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "SQL & BI Dashboards",
                        "skills": [
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 4),
                            _sk("Power BI", "Business Intelligence", "Tool", "Mandatory", 4),
                            _sk("Tableau", "Business Intelligence", "Tool", "Preferred", 3),
                            _sk("Microsoft Excel", "Business Intelligence", "Tool", "Mandatory", 4),
                            _sk("Data Visualisation", "Data & Analytics", "Domain", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "Python Analytics",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Pandas", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 4),
                            _sk("Statistical Analysis", "Data & Analytics", "Domain", "Mandatory", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Data Science",
        "description": "Statistical modeling, experimentation, predictive analytics, and feature engineering.",
        "roles": [
            {
                "name": "Data Scientist",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Python Data Science",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Scikit-learn", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("Statistical Modeling", "Data Science", "Domain", "Mandatory", 4),
                            _sk("Experimentation & A/B Testing", "Data Science", "Domain", "Mandatory", 4),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Artificial Intelligence & Machine Learning",
        "description": "Deep learning, MLOps, model training, evaluation, and production inference.",
        "roles": [
            {
                "name": "AI / ML Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "PyTorch & MLOps",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("PyTorch", "Frameworks & Libraries", "Framework", "Mandatory", 4),
                            _sk("TensorFlow", "Frameworks & Libraries", "Framework", "Preferred", 3),
                            _sk("MLOps & Model Serving", "AI & Machine Learning", "Platform", "Mandatory", 4),
                            _sk("Docker", "Cloud & DevOps", "Platform", "Mandatory", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Generative AI & LLM Development",
        "description": "RAG pipelines, prompt engineering, agentic workflows, and LLM evaluation.",
        "roles": [
            {
                "name": "Generative AI Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "RAG & Agentic LLM Stack",
                        "skills": [
                            _sk("Python", "Programming & Query Languages", "Language", "Mandatory", 4),
                            _sk("Retrieval-Augmented Generation (RAG)", "Generative AI", "Domain", "Mandatory", 4),
                            _sk("Vector Databases", "Databases", "Database", "Mandatory", 4),
                            _sk("Prompt Engineering & Evaluation", "Generative AI", "Domain", "Mandatory", 4),
                            _sk("FastAPI", "Frameworks & Libraries", "Framework", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Cloud Computing",
        "description": "Cloud architecture, IAM, serverless, networking, and multi-region resilience.",
        "roles": [
            {
                "name": "Cloud Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "AWS Cloud",
                        "skills": [
                            _sk("AWS", "Cloud Platforms", "Platform", "Mandatory", 4),
                            _sk("Terraform", "Infrastructure as Code", "Tool", "Mandatory", 4),
                            _sk("IAM & Cloud Security", "Cloud Security", "Domain", "Mandatory", 4),
                            _sk("Docker", "Cloud & DevOps", "Platform", "Mandatory", 3),
                        ],
                    },
                    {
                        "name": "Azure / GCP Cloud",
                        "skills": [
                            _sk("Azure", "Cloud Platforms", "Platform", "Mandatory", 4),
                            _sk("Google Cloud Platform (GCP)", "Cloud Platforms", "Platform", "Preferred", 3),
                            _sk("Terraform", "Infrastructure as Code", "Tool", "Mandatory", 4),
                            _sk("Kubernetes", "Cloud & DevOps", "Platform", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "DevOps & Infrastructure",
        "description": "CI/CD automation, container orchestration, observability, and SRE.",
        "roles": [
            {
                "name": "DevOps Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Kubernetes & CI/CD",
                        "skills": [
                            _sk("Kubernetes", "Cloud & DevOps", "Platform", "Mandatory", 4),
                            _sk("Docker", "Cloud & DevOps", "Platform", "Mandatory", 4),
                            _sk("CI/CD Pipelines (GitHub Actions / Jenkins)", "DevOps", "Tool", "Mandatory", 4),
                            _sk("Terraform", "Infrastructure as Code", "Tool", "Mandatory", 4),
                            _sk("Linux Administration", "Operating Systems", "Platform", "Mandatory", 4),
                            _sk("Prometheus & Grafana", "Observability", "Tool", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Cybersecurity",
        "description": "SOC monitoring, vulnerability assessment, IAM, and application security.",
        "roles": [
            {
                "name": "Cybersecurity Analyst",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "SOC & SIEM Operations",
                        "skills": [
                            _sk("SIEM Monitoring", "Cybersecurity", "Tool", "Mandatory", 4),
                            _sk("Vulnerability Assessment", "Cybersecurity", "Domain", "Mandatory", 4),
                            _sk("Network Security & Firewalls", "Cybersecurity", "Domain", "Mandatory", 4),
                            _sk("Incident Response", "Cybersecurity", "Domain", "Mandatory", 4),
                            _sk("OWASP Top 10", "Application Security", "Domain", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Software Testing & QA Automation",
        "description": "Automated E2E, API, and performance testing frameworks.",
        "roles": [
            {
                "name": "QA Automation Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Playwright / Selenium Automation",
                        "skills": [
                            _sk("Playwright", "Testing & Quality", "Tool", "Mandatory", 4),
                            _sk("Selenium", "Testing & Quality", "Tool", "Preferred", 3),
                            _sk("API Testing (Postman / RestAssured)", "Testing & Quality", "Tool", "Mandatory", 4),
                            _sk("TypeScript", "Programming & Query Languages", "Language", "Mandatory", 3),
                            _sk("CI/CD Test Integration", "DevOps", "Domain", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Database Administration",
        "description": "Database tuning, backup/recovery, replication, and schema governance.",
        "roles": [
            {
                "name": "Database Administrator",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "PostgreSQL / Oracle / SQL Server",
                        "skills": [
                            _sk("PostgreSQL", "Databases", "Database", "Mandatory", 4),
                            _sk("SQL", "Programming & Query Languages", "Database", "Mandatory", 5),
                            _sk("Query Performance Tuning", "Databases", "Domain", "Mandatory", 4),
                            _sk("Backup & Disaster Recovery", "Databases", "Domain", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "UI/UX Design",
        "description": "User research, wireframing, design systems, and interactive prototyping.",
        "roles": [
            {
                "name": "UI/UX Designer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Figma & Design Systems",
                        "skills": [
                            _sk("Figma", "Design Tools", "Tool", "Mandatory", 4),
                            _sk("User Research & Usability Testing", "UX Design", "Domain", "Mandatory", 4),
                            _sk("Design Systems", "UI Design", "Domain", "Mandatory", 4),
                            _sk("Wireframing & Prototyping", "UX Design", "Domain", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "Business Analysis",
        "description": "Requirements elicitation, process modeling, stakeholder alignment, and UAT.",
        "roles": [
            {
                "name": "Business Analyst",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Agile BA & Process Modeling",
                        "skills": [
                            _sk("Requirements Gathering", "Business Analysis", "Domain", "Mandatory", 4),
                            _sk("BPMN & Process Modeling", "Business Analysis", "Domain", "Mandatory", 4),
                            _sk("SQL", "Programming & Query Languages", "Database", "Preferred", 3),
                            _sk("Jira & Confluence", "Collaboration Tools", "Tool", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "SEO & Digital Marketing",
        "description": "Technical SEO, analytics, search console, content optimization, and campaign attribution.",
        "roles": [
            {
                "name": "SEO Analyst",
                "default_industry": "Digital Marketing & Growth",
                "stacks": [
                    {
                        "name": "Technical & Content SEO",
                        "skills": [
                            _sk("On-Page SEO", "SEO", "Domain", "Mandatory", 4),
                            _sk("Technical SEO", "SEO", "Domain", "Mandatory", 4),
                            _sk("Keyword Research", "SEO", "Domain", "Mandatory", 4),
                            _sk("Google Search Console", "Analytics Tools", "Tool", "Mandatory", 4),
                            _sk("Google Analytics 4", "Analytics Tools", "Tool", "Mandatory", 4),
                            _sk("Ahrefs", "SEO Tools", "Tool", "Preferred", 3),
                        ],
                    },
                ],
            },
        ],
    },
    {
        "name": "IT Support & Networking",
        "description": "Enterprise helpdesk, Active Directory, TCP/IP networking, and endpoint security.",
        "roles": [
            {
                "name": "IT Support & Network Engineer",
                "default_industry": "Information Technology Services",
                "stacks": [
                    {
                        "name": "Windows & TCP/IP Infrastructure",
                        "skills": [
                            _sk("TCP/IP Networking", "Networking", "Domain", "Mandatory", 4),
                            _sk("Active Directory", "Identity & Access", "Platform", "Mandatory", 4),
                            _sk("DNS", "Networking", "Domain", "Mandatory", 4),
                            _sk("DHCP", "Networking", "Domain", "Mandatory", 3),
                            _sk("ITSM & Incident Ticketing", "IT Operations", "Tool", "Mandatory", 4),
                        ],
                    },
                ],
            },
        ],
    },
)


def ensure_taxonomy_seeded(db: Session) -> None:
    """Idempotently seed all 18 IT domains, roles, and technology stacks into configurable DB tables."""
    existing_domains = {
        d.slug: d
        for d in db.execute(select(TaxonomyDomain)).scalars().all()
    }
    existing_roles = {
        r.slug: r
        for r in db.execute(select(TaxonomyRole)).scalars().all()
    }
    existing_stacks = {
        s.slug: s
        for s in db.execute(select(TaxonomyTechStack)).scalars().all()
    }

    changed = False
    for dom_spec in _SEED_TAXONOMY:
        dom_slug = _slugify(dom_spec["name"])
        dom = existing_domains.get(dom_slug)
        if dom is None:
            dom = TaxonomyDomain(
                name=dom_spec["name"],
                slug=dom_slug,
                description=dom_spec.get("description"),
                is_custom=False,
            )
            db.add(dom)
            db.flush()
            existing_domains[dom_slug] = dom
            changed = True

        for role_spec in dom_spec["roles"]:
            role_slug = _slugify(f"{dom_slug}-{role_spec['name']}")
            role = existing_roles.get(role_slug)
            if role is None:
                role = TaxonomyRole(
                    domain_id=dom.id,
                    name=role_spec["name"],
                    slug=role_slug,
                    default_industry=role_spec.get(
                        "default_industry", "Information Technology Services"
                    ),
                    is_custom=False,
                )
                db.add(role)
                db.flush()
                existing_roles[role_slug] = role
                changed = True

            for stack_spec in role_spec["stacks"]:
                stack_slug = _slugify(f"{role_slug}-{stack_spec['name']}")
                if stack_slug not in existing_stacks:
                    stack = TaxonomyTechStack(
                        role_id=role.id,
                        name=stack_spec["name"],
                        slug=stack_slug,
                        skills_json=stack_spec["skills"],
                        is_custom=False,
                    )
                    db.add(stack)
                    existing_stacks[stack_slug] = stack
                    changed = True

    if changed:
        from app.services.role_taxonomy_store import register_source_identities
        register_source_identities(db)
        db.commit()


def get_taxonomy_hierarchy(db: Session) -> list[dict[str, Any]]:
    """Return Domain -> Role -> Technology Stack hierarchy."""
    ensure_taxonomy_seeded(db)
    domains = (
        db.execute(
            select(TaxonomyDomain)
            .options(joinedload(TaxonomyDomain.roles).joinedload(TaxonomyRole.stacks))
            .order_by(TaxonomyDomain.id)
        )
        .unique()
        .scalars()
        .all()
    )
    return [
        {
            "id": d.id,
            "name": d.name,
            "slug": d.slug,
            "description": d.description,
            "is_custom": d.is_custom,
            "roles": [
                {
                    "id": r.id,
                    "name": r.name,
                    "slug": r.slug,
                    "default_industry": r.default_industry,
                    "is_custom": r.is_custom,
                    "stacks": [
                        {
                            "id": s.id,
                            "name": s.name,
                            "slug": s.slug,
                            "skill_count": len(s.skills_json or []),
                            "skills": s.skills_json or [],
                            "is_custom": s.is_custom,
                        }
                        for s in sorted(r.stacks, key=lambda item: item.id)
                    ],
                }
                for r in sorted(d.roles, key=lambda item: item.id)
            ],
        }
        for d in domains
    ]


def create_taxonomy_domain(
    db: Session, *, name: str, description: str | None = None
) -> dict[str, Any]:
    ensure_taxonomy_seeded(db)
    cleaned = name.strip()
    slug = _slugify(cleaned)
    existing = db.execute(
        select(TaxonomyDomain).where(
            (TaxonomyDomain.slug == slug) | (TaxonomyDomain.name == cleaned)
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise ValueError(f"Domain '{cleaned}' already exists.")
    dom = TaxonomyDomain(name=cleaned, slug=slug, description=description, is_custom=True)
    db.add(dom)
    from app.services.role_taxonomy_store import register_source_identities
    register_source_identities(db)
    db.commit()
    db.refresh(dom)
    return {"id": dom.id, "name": dom.name, "slug": dom.slug, "description": dom.description, "is_custom": True}


def create_taxonomy_role(
    db: Session,
    *,
    domain_id: int,
    name: str,
    default_industry: str = "Information Technology Services",
    description: str | None = None,
) -> dict[str, Any]:
    ensure_taxonomy_seeded(db)
    dom = db.get(TaxonomyDomain, domain_id)
    if dom is None:
        raise ValueError("Target domain not found.")
    cleaned = name.strip()
    slug = _slugify(f"{dom.slug}-{cleaned}")
    existing = db.execute(select(TaxonomyRole).where(TaxonomyRole.slug == slug)).scalar_one_or_none()
    if existing is not None:
        raise ValueError(f"Role '{cleaned}' already exists in '{dom.name}'.")
    role = TaxonomyRole(
        domain_id=dom.id,
        name=cleaned,
        slug=slug,
        default_industry=default_industry.strip() or "Information Technology Services",
        description=description,
        is_custom=True,
    )
    db.add(role)
    from app.services.role_taxonomy_store import register_source_identities
    register_source_identities(db)
    db.commit()
    db.refresh(role)
    return {
        "id": role.id,
        "domain_id": dom.id,
        "name": role.name,
        "slug": role.slug,
        "default_industry": role.default_industry,
        "is_custom": True,
    }


def create_taxonomy_stack(
    db: Session,
    *,
    role_id: int,
    name: str,
    skills: list[dict[str, Any]],
    experience_notes: str | None = None,
) -> dict[str, Any]:
    ensure_taxonomy_seeded(db)
    role = db.get(TaxonomyRole, role_id)
    if role is None:
        raise ValueError("Target role not found.")
    cleaned = name.strip()
    slug = _slugify(f"{role.slug}-{cleaned}")
    existing = db.execute(
        select(TaxonomyTechStack).where(TaxonomyTechStack.slug == slug)
    ).scalar_one_or_none()
    if existing is not None:
        raise ValueError(f"Technology stack '{cleaned}' already exists for '{role.name}'.")
    normalized_skills = [
        {
            "skill_name": str(item.get("skill_name", "")).strip(),
            "skill_category": str(item.get("skill_category") or "Technical & Domain").strip(),
            "skill_group": str(item.get("skill_group") or "Tool").strip(),
            "requirement_type": (
                "Preferred"
                if str(item.get("requirement_type", "")).strip().lower() == "preferred"
                else "Mandatory"
            ),
            "base_proficiency": max(1, min(5, int(item.get("base_proficiency") or 3))),
            "definition": str(
                item.get("definition")
                or f"Apply {item.get('skill_name', '')} in {cleaned} delivery."
            ).strip(),
        }
        for item in skills
        if str(item.get("skill_name", "")).strip()
    ]
    if not normalized_skills:
        raise ValueError("At least one valid skill is required for a technology stack.")
    stack = TaxonomyTechStack(
        role_id=role.id,
        name=cleaned,
        slug=slug,
        skills_json=normalized_skills,
        experience_notes=experience_notes,
        is_custom=True,
    )
    db.add(stack)
    from app.services.role_taxonomy_store import register_source_identities
    register_source_identities(db)
    db.commit()
    db.refresh(stack)
    return {
        "id": stack.id,
        "role_id": role.id,
        "name": stack.name,
        "slug": stack.slug,
        "skills": stack.skills_json,
        "is_custom": True,
    }


def build_stack_rows(
    db: Session,
    *,
    role_name: str,
    domain: str | None,
    industry: str | None,
    tech_stacks: list[str],
    role_pixel_prefix: str,
) -> tuple[list[dict[str, Any]], list[str], str, str]:
    """Resolve selected technology stacks from DB master data into Role-Specific skill rows."""
    ensure_taxonomy_seeded(db)
    wanted = {s.strip().lower() for s in tech_stacks if s and s.strip()}
    if not wanted:
        return [], [], domain or "Information Technology", industry or "Information Technology Services"

    stmt = (
        select(TaxonomyTechStack)
        .join(TaxonomyRole, TaxonomyTechStack.role_id == TaxonomyRole.id)
        .join(TaxonomyDomain, TaxonomyRole.domain_id == TaxonomyDomain.id)
        .options(joinedload(TaxonomyTechStack.role).joinedload(TaxonomyRole.domain))
    )
    all_stacks = db.execute(stmt).scalars().all()
    matched = [
        s
        for s in all_stacks
        if s.name.strip().lower() in wanted or s.slug.strip().lower() in wanted
    ]
    if not matched:
        return [], [], domain or "Information Technology", industry or "Information Technology Services"

    resolved_domain = domain or matched[0].role.domain.name
    resolved_industry = industry or matched[0].role.default_industry
    rows: list[dict[str, Any]] = []
    matched_names: list[str] = []
    idx = 0
    for stack in matched:
        matched_names.append(stack.name)
        for sk in stack.skills_json or []:
            idx += 1
            lvl_label, lvl_num = resolve_proficiency(int(sk.get("base_proficiency") or 3))
            rows.append(
                {
                    "pixel_id": f"{role_pixel_prefix}-STK-{idx:03d}",
                    "role_name": role_name,
                    "domain": resolved_domain,
                    "industry": resolved_industry,
                    "approval_id": None,
                    "skill_id": f"STK-{stack.id}-{idx:03d}",
                    "skill_name": sk["skill_name"],
                    "skill_category": sk.get("skill_category") or "Technical & Domain",
                    "skill_type": "Role-Specific",
                    "tech_stack": stack.name,
                    "requirement_type": sk.get("requirement_type") or "Mandatory",
                    "skill_group": sk.get("skill_group") or "Domain",
                    "definition": sk.get("definition"),
                    "required_level": lvl_label,
                    "required_proficiency": lvl_num,
                    "importance": (
                        "High" if sk.get("requirement_type") == "Mandatory" else "Medium"
                    ),
                    "skill_trend": "Insufficient data",
                    "trend_ratio": None,
                    "origin": "knowledge_base",
                    "source_type": "Organization",
                }
            )
    return rows, matched_names, resolved_domain, resolved_industry

