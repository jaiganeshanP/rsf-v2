"""Curated competency definitions for Frameworks & Technologies (S009, S016, S017, S021, S022, S035, S036, S049, S054, S055, S058, S059, S060, S061)."""

from typing import Any

FRAMEWORKS_SKILLS: dict[str, dict[str, Any]] = {
    "S009": {
        "id": "S009",
        "name": "Generative AI for Data Analytics",
        "category": "Frameworks & Technologies",
        "definition": "Use generative AI to assist analysis, query drafting and reporting with validation.",
        "levels": {
            1: {
                "learning_outcomes": ["Formulate clear natural language prompts to generate SQL queries and analytical code.", "Understand the risk of LLM hallucinations in numerical reasoning.", "Validate AI-generated code against known ground-truth datasets."],
                "concepts_and_subskills": ["Prompt structure (context, instruction, constraints)", "Zero-shot vs few-shot prompting", "Hallucination risks in statistical synthesis", "Ground-truth verification checks"],
                "practical_exercises": [{"title": "AI Query Drafting & Verification", "description": "Draft SQL queries using an LLM prompt, execute against a test database, and verify calculation accuracy manually.", "task_type": "prompt_and_verify"}],
                "expected_performance": "Uses LLM tools to assist routine query and code drafting, systematically verifying syntax and results.",
                "assessment_criteria": ["Rigorous verification of generated SQL", "Identification of false premises or hallucinations", "Clear prompt constraints"],
                "evidence_of_proficiency": "Audit log comparing AI-drafted SQL against verified final production queries.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Build structured prompts providing schema DDL and few-shot examples for automated Text-to-SQL.", "Use AI coding assistants (Copilot, Cursor) to write data transformation scripts with unit tests.", "Synthesize narrative executive summaries from structured business metrics with guardrails."],
                "concepts_and_subskills": ["DDL-in-context prompting", "Few-shot dynamic exemplars", "AI-assisted unit test generation", "Format constraints (JSON, Markdown output enforcement)"],
                "practical_exercises": [{"title": "Automated Text-to-SQL Generator", "description": "Create an automated prompt workflow passing table schemas and few-shot examples to generate validated reporting queries.", "task_type": "text_to_sql"}],
                "expected_performance": "Autonomously leverages LLM prompting pipelines to accelerate data engineering and executive summarization.",
                "assessment_criteria": ["Deterministic JSON/SQL output formatting", "Reliable handling of edge cases in generated code", "Accurate metric commentary"],
                "evidence_of_proficiency": "Text-to-SQL pipeline repository with benchmarked test cases.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Integrate LLM APIs into automated analytics pipelines with JSON schema validation (Pydantic / Instructor).", "Implement automated validation guardrails verifying AI mathematical assertions against underlying data.", "Manage token context window limits, cost tracking, and model selection (GPT-4o, Claude 3.5 Sonnet, Gemini)."],
                "concepts_and_subskills": ["Structured LLM outputs (function calling / tools)", "Instructor & Pydantic schema validation", "Guardrails AI / NeMo Guardrails", "Token budget tracking and model latency routing"],
                "practical_exercises": [{"title": "Guardrailed Financial Narrative Generator", "description": "Build a pipeline that takes quarterly P&L numbers, generates an executive narrative via LLM, and programmatically validates every numerical claim.", "task_type": "guardrailed_pipeline"}],
                "expected_performance": "Develops production-grade LLM analytical workflows with automated schema validation and numerical verification.",
                "assessment_criteria": ["Zero unverified numerical claims in generated output", "Strict schema conformity on 100% of responses", "Cost-effective model routing"],
                "evidence_of_proficiency": "Production Python service generating validated financial commentary with guardrail tests.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Build multi-step autonomous data analysis agents with code interpreter execution environments (LangChain, LlamaIndex).", "Implement quantitative evaluation frameworks (Ragas, DeepEval, prompt regression suites).", "Fine-tune open-source models (Llama 3, Mistral) on enterprise domain SQL schemas and metrics."],
                "concepts_and_subskills": ["Code Interpreter sandboxes (E2B, Docker sandboxes)", "Autonomous agent tool calling loops", "LLM evaluation metrics (Faithfulness, Answer Relevance)", "LoRA / QLoRA fine-tuning for domain Text-to-SQL"],
                "practical_exercises": [{"title": "Autonomous Analytics Agent Sandbox", "description": "Construct an agent that receives natural language questions, writes Python/SQL code, executes in a secure sandbox, inspects errors, and plots results.", "task_type": "autonomous_agent"}],
                "expected_performance": "Engineers autonomous analytical agents, sandboxed code execution, and quantitative LLM evaluation suites.",
                "assessment_criteria": ["Safe isolated code execution without security risk", "Systematic evaluation scores above 90% benchmark accuracy", "Autonomous self-correction on execution error"],
                "evidence_of_proficiency": "Benchmarked Autonomous Data Agent codebase with evaluation framework reports.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Generative AI analytics platforms, privacy boundaries, and model governance.", "Establish corporate AI acceptable use policies, copyright controls, and confidential data redaction protocols.", "Lead enterprise data democratization strategy integrating conversational intelligence across business units."],
                "concepts_and_subskills": ["Enterprise GenAI platform architecture", "Confidential computing & private VPC LLM deployments", "AI Model Risk Governance & compliance", "Corporate data democratization strategy"],
                "practical_exercises": [{"title": "Enterprise Conversational BI Platform Strategy", "description": "Architect a self-service conversational analytics platform deployed in private VPC with zero data retention and strict PII redacting proxies.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal AI Analytics Architect setting corporate generative AI vision, security architecture, and model governance.",
                "assessment_criteria": ["Complete privacy and confidential data compliance", "Clear enterprise ROI and adoption metrics", "Robust architectural guardrails against data exfiltration"],
                "evidence_of_proficiency": "Enterprise Generative AI Analytics Architecture Blueprint and Governance Framework.", "hours": 50.0
            }
        }
    },
    "S016": {
        "id": "S016",
        "name": "React",
        "category": "Frameworks & Technologies",
        "definition": "Build component-based user interfaces using React.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand JSX syntax, component hierarchies, and props passing.", "Manage local component state using the useState hook.", "Render dynamic lists with unique keys and handle DOM events."],
                "concepts_and_subskills": ["JSX rules and React.createElement", "Functional components & props", "useState hook", "List rendering with keys", "SyntheticEvent handling"],
                "practical_exercises": [{"title": "Task List Component", "description": "Build an interactive task list component with add, toggle complete, and delete actions.", "task_type": "react_component"}],
                "expected_performance": "Builds working React components managing local state and props under guidance.",
                "assessment_criteria": ["Clean component breakdown", "Unique key usage on list items", "Immutable state updating"],
                "evidence_of_proficiency": "Functional React component with clean JSX and local state.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Manage side effects and API data fetching using useEffect and cleanup functions.", "Share state across component subtrees using React Context and useContext.", "Author custom reusable hooks encapsulating stateful business logic."],
                "concepts_and_subskills": ["useEffect dependency arrays and cleanup", "useContext and Context Provider pattern", "Custom hook authoring (useDebounce, useWindowSize)", "useRef for DOM referencing and mutable values", "Component lifecycle phases"],
                "practical_exercises": [{"title": "Data-Fetching Dashboard with Custom Hook", "description": "Create a custom useFetch hook to load paginated records from a REST API with loading spinners and error states.", "task_type": "custom_hook_app"}],
                "expected_performance": "Autonomously builds multi-component applications with custom hooks and Context state management.",
                "assessment_criteria": ["Zero infinite re-render loops in useEffect", "Proper cleanup of event listeners and abort controllers", "Clean custom hook encapsulation"],
                "evidence_of_proficiency": "Modular React application with custom hooks and passing Jest/RTL unit tests.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Optimize rendering performance using useMemo, useCallback, and React.memo.", "Manage complex server state using TanStack Query (React Query) with cache invalidation.", "Implement accessible, keyboard-navigable UI components conforming to WAI-ARIA guidelines."],
                "concepts_and_subskills": ["useMemo and useCallback profiling", "TanStack Query (useQuery, useMutation, queryClient.invalidateQueries)", "WAI-ARIA accessibility roles and focus management", "Error Boundaries (componentDidCatch)", "React Portals & Modals"],
                "practical_exercises": [{"title": "Accessible Modal & Optimized Data Table", "description": "Build an accessible modal dialog with focus trapping, alongside a virtualized data table fetching data via TanStack Query.", "task_type": "accessible_ui"}],
                "expected_performance": "Develops high-performance, accessible React applications leveraging server-state caches.",
                "assessment_criteria": ["Elimination of wasteful re-renders verified via React DevTools Profiler", "Full keyboard navigation and ARIA attribute compliance", "Optimistic mutation updates in TanStack Query"],
                "evidence_of_proficiency": "Production React component suite tested with React Testing Library and axe-core.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Architect full-stack applications using Next.js App Router, React Server Components (RSC), and Server Actions.", "Diagnose client-side jank, layout shifts (CLS), and reduce bundle size via dynamic imports (code splitting).", "Implement state management architectures for complex apps using Zustand or Redux Toolkit."],
                "concepts_and_subskills": ["React Server Components vs Client Components ('use client')", "Next.js App Router (loading.tsx, error.tsx, layout.tsx)", "Server Actions and streaming with Suspense", "React Profiler flamegraph analysis", "Bundle analysis (@next/bundle-analyzer)"],
                "practical_exercises": [{"title": "High-Performance Next.js App Router Platform", "description": "Build a Next.js application leveraging streaming Suspense, Server Components for data fetching, and dynamic code splitting to achieve 100 Lighthouse score.", "task_type": "nextjs_platform"}],
                "expected_performance": "Architects Next.js Server Component applications, optimizes Core Web Vitals, and eliminates bundle bloat.",
                "assessment_criteria": ["Zero hydration mismatch errors", "Lighthouse Performance Score >=95", "Optimal server-client component boundary placement"],
                "evidence_of_proficiency": "Production Next.js application repository with bundle audit and performance benchmarks.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise Design Systems, component libraries, and micro-frontend architectures.", "Establish organization-wide React standards, accessibility enforcement, and automated visual regression testing.", "Contribute to React ecosystem tooling, compiler extensions, or core open-source libraries."],
                "concepts_and_subskills": ["Design System architecture (Storybook, Tailwind, Radix UI primitives)", "Automated Visual Regression testing (Playwright, Chromatic)", "React Compiler (React Forget) mechanics", "Enterprise micro-frontends and Module Federation"],
                "practical_exercises": [{"title": "Enterprise Design System & Component Library", "description": "Architect an enterprise component library with automated accessibility tests, Storybook documentation, and npm package publishing.", "task_type": "design_system"}],
                "expected_performance": "Principal Frontend Architect setting enterprise React architecture, design systems, and engineering standards.",
                "assessment_criteria": ["Enterprise-wide design system adoption across squads", "Strict WCAG 2.1 AA accessibility compliance", "High developer velocity and zero UI regression defects"],
                "evidence_of_proficiency": "Enterprise Design System repository with Storybook and automated visual test pipelines.", "hours": 50.0
            }
        }
    },
    "S017": {
        "id": "S017",
        "name": "Node.js",
        "category": "Frameworks & Technologies",
        "definition": "Build server-side applications using Node.js.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the Node.js runtime, module system (CommonJS vs ES Modules), and package.json.", "Build basic HTTP servers using the native http module and Express.js.", "Perform file system operations asynchronously using the fs/promises module."],
                "concepts_and_subskills": ["Node.js runtime environment", "npm / npx package management", "CommonJS (require) vs ESM (import)", "Basic Express.js routes (app.get, app.post)", "fs and path standard library modules"],
                "practical_exercises": [{"title": "RESTful File Server", "description": "Build an Express.js server that accepts JSON payloads and saves records to local disk with timestamped filenames.", "task_type": "backend_server"}],
                "expected_performance": "Builds basic Express.js servers with routing and file operations under supervision.",
                "assessment_criteria": ["Clean route handler organization", "Proper HTTP status codes returned (200, 400, 404)", "Non-blocking file I/O"],
                "evidence_of_proficiency": "Tested Express.js API repository running locally with curl verification.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Design modular Express/Fastify REST APIs with middleware pipelines (logging, auth, error handling).", "Connect Node.js backends to PostgreSQL / MongoDB using ORMs (Prisma, TypeORM, Mongoose).", "Implement user authentication using JWT and password hashing (bcrypt)."],
                "concepts_and_subskills": ["Express middleware chain (req, res, next)", "Database connection pooling", "JWT token signing and verification", "Environment variable management (dotenv)", "Input validation middleware (Zod, Joi)"],
                "practical_exercises": [{"title": "Authenticated REST API with Prisma", "description": "Create a multi-tier Express API with JWT authentication, Zod input validation, and PostgreSQL persistence via Prisma.", "task_type": "auth_api"}],
                "expected_performance": "Autonomously builds authenticated backend APIs with database persistence and structured error handling.",
                "assessment_criteria": ["Secure password hashing and token generation", "Validation errors returned with structured 400 details", "Clean separation of controllers, services, and repositories"],
                "evidence_of_proficiency": "Full backend API repository with automated unit and integration tests.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Process large datasets with minimal memory footprint using Node.js Streams and Buffers.", "Understand event-driven architecture using EventEmitter and manage asynchronous concurrency (p-limit).", "Implement background job queues using BullMQ / Redis."],
                "concepts_and_subskills": ["Readable, Writable, and Transform Streams", "pipeline() and backpressure handling", "EventEmitter pattern", "BullMQ background worker processing", "Graceful shutdown handling (SIGTERM, SIGINT)"],
                "practical_exercises": [{"title": "Streaming CSV Ingestion Pipeline with BullMQ", "description": "Build a streaming ETL service processing a 2GB CSV file with Transform streams and distributing jobs to BullMQ workers.", "task_type": "streaming_service"}],
                "expected_performance": "Builds streaming pipelines with backpressure handling and background job queues.",
                "assessment_criteria": ["Flat memory usage during multi-gigabyte file processing", "Proper backpressure management preventing memory overflow", "Reliable job queue retry and dead-letter handling"],
                "evidence_of_proficiency": "Production streaming service code with memory profile graph demonstrating flat memory consumption.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Diagnose Event Loop blocking, profile CPU consumption (Clinic.js, 0x), and analyze heap dumps for memory leaks.", "Scale Node.js processes across multi-core systems using Cluster module or PM2.", "Implement parallel CPU-bound compute using Worker Threads (worker_threads)."],
                "concepts_and_subskills": ["Event Loop lag monitoring (libuv thread pool)", "Clinic.js Doctor, Bubbleprof, and Flamegraphs", "Heap snapshot analysis and V8 GC metrics", "Worker Threads and SharedArrayBuffer", "Cluster module & socket sharing"],
                "practical_exercises": [{"title": "Event Loop Unblocking & Flamegraph Optimization", "description": "Profile an unoptimized crypto/parsing service blocking the Event Loop, offload compute to Worker Threads, and verify latency drops from 800ms to 12ms under load.", "task_type": "performance_refactor"}],
                "expected_performance": "Diagnoses Event Loop stalls, eliminates memory leaks, and offloads heavy compute to Worker Threads.",
                "assessment_criteria": ["Elimination of Event Loop lag spikes under load", "Clear flamegraph analysis identifying bottlenecks", "Robust Worker Thread lifecycle management"],
                "evidence_of_proficiency": "Performance tuning report with Clinic.js flamegraph and load test benchmarks.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise distributed microservice platforms using NestJS, gRPC, and Apache Kafka.", "Establish enterprise Node.js security posture, supply chain integrity (npm audit, Snyk), and container hardening.", "Govern enterprise Node.js runtime standards, version lifecycle, and cloud-native observability."],
                "concepts_and_subskills": ["Enterprise NestJS architecture and dependency injection", "gRPC / Protocol Buffers high-speed RPC", "Supply chain security (Software Bill of Materials / SBOM)", "Distributed tracing (OpenTelemetry integration)", "Zero-downtime rolling deployment governance"],
                "practical_exercises": [{"title": "Enterprise Distributed Microservices Platform", "description": "Architect a NestJS microservices platform communicating via gRPC and Kafka with distributed OpenTelemetry tracing and automated health checks.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Backend Architect setting enterprise Node.js standards, microservices infrastructure, and security governance.",
                "assessment_criteria": ["High-throughput sub-10ms inter-service communication", "Complete distributed trace propagation", "Enterprise security compliance and zero critical CVEs"],
                "evidence_of_proficiency": "Enterprise Node.js Microservices Architecture Blueprint and Production SDK.", "hours": 50.0
            }
        }
    },
    "S021": {
        "id": "S021",
        "name": "Docker",
        "category": "Frameworks & Technologies",
        "definition": "Package and run applications in containers.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand containerization concepts: images, containers, and Docker daemon.", "Write simple single-stage Dockerfiles and build images using docker build.", "Run, stop, and inspect containers using docker run, docker ps, and docker logs."],
                "concepts_and_subskills": ["Containers vs Virtual Machines", "Dockerfile instructions (FROM, WORKDIR, COPY, RUN, CMD, EXPOSE)", "docker run port mapping (-p) and environment flags (-e)", "docker ps and docker logs", "Docker Hub pulling and tagging"],
                "practical_exercises": [{"title": "Node.js Web App Containerization", "description": "Write a Dockerfile packaging a simple web application, build the image, and run it with local port forwarding.", "task_type": "docker_build"}],
                "expected_performance": "Packages applications into working Docker images and runs containers locally.",
                "assessment_criteria": ["Successful image build without caching errors", "Application accessible via mapped localhost port", "Appropriate base image selection"],
                "evidence_of_proficiency": "Dockerfile and running container verified via docker ps.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Author Multi-Stage Dockerfiles to produce minimal, lightweight production images.", "Orchestrate multi-container local environments using Docker Compose (web + database).", "Persist data across container restarts using Docker Volumes and bind mounts."],
                "concepts_and_subskills": ["Multi-stage builds (builder stage vs runner stage)", "Docker Compose (services, networks, volumes, environment)", "Named volumes vs bind mounts", "Layer caching optimization (ordering COPY package.json before source)", ".dockerignore file usage"],
                "practical_exercises": [{"title": "Multi-Stage Build & Compose Stack", "description": "Write a multi-stage Dockerfile reducing an image from 1.2GB to 85MB, and launch a complete web and Postgres stack with Docker Compose.", "task_type": "compose_environment"}],
                "expected_performance": "Builds optimized multi-stage images and orchestrates local development environments with Docker Compose.",
                "assessment_criteria": ["Significant image size reduction (>80%)", "Data persistence verified in database volume", "Clean service dependency startup in Compose"],
                "evidence_of_proficiency": "Multi-stage Dockerfile and docker-compose.yml stack with verified persistence.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Harden container security: run containers as non-root users and scan images for vulnerabilities using Docker Scout / Trivy.", "Configure advanced Docker networking (bridge, overlay, custom DNS resolution).", "Implement container health checks (HEALTHCHECK) and logging drivers."],
                "concepts_and_subskills": ["Non-root user configuration (USER appuser)", "Vulnerability scanning (Trivy / Docker Scout)", "Docker networking & service discovery", "HEALTHCHECK instruction in Dockerfile", "Container resource constraints (--memory, --cpus)"],
                "practical_exercises": [{"title": "Hardened Non-Root Production Container", "description": "Refactor a Dockerfile to run as an unprivileged user, configure HEALTHCHECK, and eliminate all High/Critical Trivy vulnerabilities.", "task_type": "container_hardening"}],
                "expected_performance": "Hardens container images against security vulnerabilities and configures container health checks.",
                "assessment_criteria": ["Verified non-root container execution (UID != 0)", "Zero Critical/High CVEs in image scan report", "Operational healthcheck reporting healthy status"],
                "evidence_of_proficiency": "Hardened Dockerfile and clean Trivy security scan report.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Build multi-architecture images (amd64, arm64) using Docker Buildx and QEMU.", "Configure rootless Docker daemons and secure container runtime isolation (gVisor / Kata Containers).", "Optimize enterprise CI/CD caching with BuildKit remote cache backends (GitHub Actions / registry cache)."],
                "concepts_and_subskills": ["Docker Buildx & multi-arch manifest lists", "Docker BuildKit advanced caching (cache-from, cache-to)", "Rootless Docker execution", "Container runtime security & Linux capabilities (cap-drop)", "Private container registry management (ECR / Harbor)"],
                "practical_exercises": [{"title": "Multi-Arch Buildx Pipeline with Remote Caching", "description": "Configure a CI pipeline building multi-arch (linux/amd64 and linux/arm64) images with BuildKit remote caching, reducing CI build times by 70%.", "task_type": "buildx_pipeline"}],
                "expected_performance": "Engineers multi-architecture build pipelines, optimizes CI caching, and hardens container runtime security.",
                "assessment_criteria": ["Successful multi-arch image push to registry", "Measurable CI build time acceleration via BuildKit cache", "Strict capability dropping applied"],
                "evidence_of_proficiency": "CI workflow file and multi-architecture image digest in registry.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise container platform governance, supply chain security, and cryptographic image signing (Cosign / Notary).", "Establish corporate base image standards, golden container pipelines, and compliance auditing.", "Govern container migration strategies and transition to Kubernetes orchestration."],
                "concepts_and_subskills": ["Cryptographic image signing (Sigstore / Cosign)", "Software Bill of Materials (SBOM) generation (Syft)", "Enterprise Container Registry governance & retention policies", "Container security compliance (CIS Docker Benchmark)"],
                "practical_exercises": [{"title": "Enterprise Golden Image Pipeline & Image Signing", "description": "Build an automated corporate base image pipeline generating SBOMs, scanning for CVEs, and signing images cryptographically before registry promotion.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Container Platform Architect establishing enterprise container security, golden image pipelines, and signing standards.",
                "assessment_criteria": ["100% compliance with CIS Docker Benchmark", "Cryptographic verification enforced in deployment admission", "Automated SBOM generation for all deployed assets"],
                "evidence_of_proficiency": "Enterprise Container Governance Policy and Automated Golden Image Pipeline Repository.", "hours": 45.0
            }
        }
    },
    "S022": {
        "id": "S022",
        "name": "Kubernetes",
        "category": "Frameworks & Technologies",
        "definition": "Deploy and orchestrate containerised workloads.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand Kubernetes architecture: Control Plane, Worker Nodes, Pods, and kubectl CLI.", "Deploy simple workloads using Pods and Deployments.", "Inspect cluster state and pod logs using kubectl (get, describe, logs)."],
                "concepts_and_subskills": ["Control Plane components (API server, etcd, scheduler)", "Pods vs Nodes", "Deployments and replica counts", "Basic kubectl commands (get, describe, logs, exec)", "YAML manifest basics"],
                "practical_exercises": [{"title": "First Kubernetes Deployment", "description": "Write a Deployment manifest running 3 replicas of an Nginx web server and inspect pod status via kubectl.", "task_type": "k8s_deployment"}],
                "expected_performance": "Deploys basic Pods and Deployments, inspecting cluster status via kubectl under supervision.",
                "assessment_criteria": ["Valid YAML manifest syntax", "All 3 pod replicas running and healthy", "Proper use of kubectl describe for troubleshooting"],
                "evidence_of_proficiency": "Kubernetes Deployment manifest and kubectl get pods command output.", "hours": 15.0
            },
            2: {
                "learning_outcomes": ["Expose applications using Services (ClusterIP, NodePort, LoadBalancer) and Ingress controllers.", "Manage configuration and secrets using ConfigMaps and Secrets.", "Configure resource requests, limits, and liveness/readiness probes."],
                "concepts_and_subskills": ["Services (ClusterIP, NodePort, LoadBalancer)", "Ingress rules and Ingress Controllers (NGINX Ingress)", "ConfigMaps and Secrets (env variables, volume mounts)", "Resource requests and limits (CPU, Memory)", "Liveness and Readiness Probes"],
                "practical_exercises": [{"title": "ConfigMap-Driven Microservice with Ingress", "description": "Deploy a backend service with externalized ConfigMap properties, database password Secret, health probes, and expose via Ingress.", "task_type": "k8s_service"}],
                "expected_performance": "Autonomously configures Services, Ingress routing, health probes, and externalized secrets.",
                "assessment_criteria": ["Probes accurately reflect application health", "Secure Secret mounting without plaintext leaks", "Successful external traffic routing via Ingress"],
                "evidence_of_proficiency": "Complete Kubernetes manifest suite with Service, Ingress, and ConfigMaps.", "hours": 25.0
            },
            3: {
                "learning_outcomes": ["Implement auto-scaling using Horizontal Pod Autoscaler (HPA) based on CPU and custom metrics.", "Manage persistent state using PersistentVolumes (PV), PersistentVolumeClaims (PVC), and StatefulSets.", "Package and deploy applications using Helm charts with parameterized values.yaml."],
                "concepts_and_subskills": ["Horizontal Pod Autoscaler (HPA) and Metrics Server", "StatefulSets vs Deployments", "StorageClasses, PV, and PVC", "Helm chart authoring (templates, values.yaml, Chart.yaml)", "Rolling updates and rollback strategies"],
                "practical_exercises": [{"title": "Parameterized Helm Chart with HPA", "description": "Author a custom Helm chart for a microservice with configurable replicas, resources, and an HPA scaling from 2 to 10 pods under CPU load.", "task_type": "helm_chart"}],
                "expected_performance": "Develops parameterized Helm charts, configures autoscaling, and manages persistent storage.",
                "assessment_criteria": ["Seamless deployment via helm install / upgrade", "HPA scaling triggered accurately under load test", "Persistent volume data retained across pod restarts"],
                "evidence_of_proficiency": "Tested Helm chart repository with verified autoscaling behavior.", "hours": 35.0
            },
            4: {
                "learning_outcomes": ["Enforce cluster security using RBAC (Roles, RoleBindings), ServiceAccounts, and NetworkPolicies.", "Implement GitOps continuous delivery pipelines using ArgoCD or Flux.", "Manage traffic routing, canary deployments, and mTLS using a Service Mesh (Istio / Linkerd)."],
                "concepts_and_subskills": ["RBAC (ClusterRole, RoleBinding) and ServiceAccount tokens", "NetworkPolicies for zero-trust pod network isolation", "GitOps principles with ArgoCD / Flux", "Service Mesh (Istio mTLS, VirtualService, Canary traffic splitting)", "Pod Security Standards (Restricted profile)"],
                "practical_exercises": [{"title": "Zero-Trust NetworkPolicies & ArgoCD Deployment", "description": "Configure strict NetworkPolicies denying unauthorized cross-namespace traffic, and automate synchronized deployment via ArgoCD GitOps.", "task_type": "gitops_and_security"}],
                "expected_performance": "Hardens cluster security with NetworkPolicies, implements service mesh mTLS, and manages GitOps pipelines.",
                "assessment_criteria": ["NetworkPolicies blocking unauthorized cross-pod communication", "Automated sync and drift detection via ArgoCD", "mTLS encryption active across all service mesh traffic"],
                "evidence_of_proficiency": "ArgoCD application manifests and verified NetworkPolicy security audit report.", "hours": 45.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise multi-cluster Kubernetes platforms across hybrid cloud environments.", "Author custom Kubernetes Operators and Custom Resource Definitions (CRDs) in Go.", "Govern enterprise cluster security compliance, policy-as-code (Kyverno / OPA Gatekeeper), and disaster recovery (Velero)."],
                "concepts_and_subskills": ["Multi-cluster management and cluster federation", "Kubernetes Operator development in Go (controller-runtime / Kubebuilder)", "Policy as Code (Kyverno, OPA Gatekeeper)", "Disaster recovery and etcd backup (Velero)", "Enterprise multi-tenancy and quota management"],
                "practical_exercises": [{"title": "Custom Operator Development & Policy Enforcement", "description": "Build a custom Kubernetes Operator in Go to automate database provisioning, and enforce strict OPA Gatekeeper security policies across clusters.", "task_type": "operator_development"}],
                "expected_performance": "Principal Kubernetes Platform Architect building custom operators, policy engines, and multi-cluster infrastructure.",
                "assessment_criteria": ["Operator successfully manages custom resource lifecycle", "Gatekeeper policies blocking privileged container creation", "Automated cluster backup and restore verified via Velero"],
                "evidence_of_proficiency": "Custom Kubernetes Operator Go repository and Enterprise Cluster Architecture Blueprint.", "hours": 55.0
            }
        }
    },
    "S035": {
        "id": "S035",
        "name": "Machine Learning",
        "category": "Frameworks & Technologies",
        "definition": "Develop and evaluate machine learning models.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand core ML paradigms: supervised, unsupervised, and reinforcement learning.", "Train basic linear regression and logistic regression models using Scikit-Learn.", "Evaluate model accuracy using train/test splits, confusion matrices, and mean squared error."],
                "concepts_and_subskills": ["Supervised vs Unsupervised learning", "Features vs Labels", "Train-Test Split (cross-validation basics)", "Linear Regression & Logistic Regression", "Evaluation metrics (Accuracy, Precision, Recall, MSE)"],
                "practical_exercises": [{"title": "Customer Churn Binary Classifier", "description": "Train a logistic regression classifier on customer usage data, calculate confusion matrix, precision, and recall.", "task_type": "model_training"}],
                "expected_performance": "Trains basic Scikit-Learn models and calculates standard evaluation metrics under supervision.",
                "assessment_criteria": ["Proper train-test data partitioning without data leakage", "Accurate calculation of confusion matrix metrics", "Working baseline model"],
                "evidence_of_proficiency": "Jupyter notebook with model training code and evaluation metric outputs.", "hours": 15.0
            },
            2: {
                "learning_outcomes": ["Perform feature engineering: scaling, encoding, missing value imputation, and feature selection.", "Train and compare tree-based ensemble models (Random Forest, Gradient Boosting / XGBoost).", "Tune hyperparameters systematically using GridSearchCV and RandomizedSearchCV."],
                "concepts_and_subskills": ["Feature Scaling (StandardScaler, MinMaxScaler)", "Categorical Encoding (OneHotEncoder, TargetEncoder)", "Random Forest and XGBoost algorithms", "Hyperparameter tuning (GridSearchCV, RandomizedSearchCV)", "K-Fold Cross-Validation"],
                "practical_exercises": [{"title": "House Price Prediction with XGBoost", "description": "Build an end-to-end regression pipeline with feature scaling, categorical encoding, and hyperparameter-tuned XGBoost model.", "task_type": "ml_pipeline"}],
                "expected_performance": "Autonomously builds end-to-end ML preprocessing pipelines and tunes ensemble models.",
                "assessment_criteria": ["Clean Scikit-Learn Pipeline integration", "Measurable improvement in validation metrics over baseline", "Prevention of data leakage during transformation"],
                "evidence_of_proficiency": "Executable Python ML pipeline script with benchmarked cross-validation results.", "hours": 25.0
            },
            3: {
                "learning_outcomes": ["Build deep neural networks using PyTorch or TensorFlow for tabular and sequence data.", "Manage model experimentation, hyperparameter tracking, and artifacts using MLflow or Weights & Biases.", "Address imbalanced datasets using resampling (SMOTE), class weighting, and PR-AUC evaluation."],
                "concepts_and_subskills": ["PyTorch / TensorFlow neural network architectures", "Loss functions, optimizers (Adam, SGD), backpropagation", "MLflow experiment tracking and model registry", "Imbalanced data techniques (SMOTE, class weights, Focal Loss)", "ROC-AUC and Precision-Recall Curves"],
                "practical_exercises": [{"title": "Imbalanced Fraud Detection with PyTorch & MLflow", "description": "Train a neural network classifier on highly imbalanced fraud transaction data, track experiments in MLflow, and evaluate with PR-AUC.", "task_type": "deep_learning_project"}],
                "expected_performance": "Trains deep neural networks, manages experiment tracking in MLflow, and handles complex class imbalance.",
                "assessment_criteria": ["PR-AUC optimization on imbalanced test set", "Systematic MLflow run logging with parameters and artifacts", "Zero gradient vanishing/exploding"],
                "evidence_of_proficiency": "PyTorch training repository with logged MLflow experiment runs and artifact checkpoints.", "hours": 35.0
            },
            4: {
                "learning_outcomes": ["Deploy production ML inference services via low-latency REST/gRPC endpoints (Triton / FastAPI).", "Implement automated feature stores (Feast) and model monitoring for data drift (Evidently AI / Great Expectations).", "Build automated CI/CD retraining pipelines (Kubeflow Pipelines / Airflow)."],
                "concepts_and_subskills": ["Real-time model serving and latency optimization", "Feature Stores (Feast) for online/offline consistency", "Concept drift and data drift detection (PSI, KS-test)", "Kubeflow / Airflow retraining DAGs", "Model quantization (ONNX, TensorRT)"],
                "practical_exercises": [{"title": "Production Inference Service & Drift Detector", "description": "Containerize an ONNX-quantized model with FastAPI serving predictions in <5ms, integrated with an automated drift monitoring alert.", "task_type": "mlops_service"}],
                "expected_performance": "Engineers production MLOps deployment pipelines, optimizes model inference speed, and detects data drift.",
                "assessment_criteria": ["Sub-10ms inference latency under load", "Automated drift detection alerting on distribution shifts", "Repeatable MLOps CI/CD retraining pipeline"],
                "evidence_of_proficiency": "Containerized ML inference service repository with automated drift detection dashboard.", "hours": 45.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise AI/ML platforms, model governance frameworks, and algorithmic bias mitigations.", "Establish regulatory compliance under AI risk guidelines (NIST AI RMF, EU AI Act, SR 11-7).", "Lead strategic machine learning technical vision, platform ROI, and organizational AI transformation."],
                "concepts_and_subskills": ["Enterprise MLOps platform architecture", "Regulatory compliance (EU AI Act, NIST AI RMF)", "Model explainability and fairness (SHAP, Fairlearn)", "Enterprise AI strategy, cost modeling, and organizational scaling"],
                "practical_exercises": [{"title": "Enterprise ML Platform & Governance Blueprint", "description": "Architect a centralized enterprise ML platform supporting 50 data scientists with automated model governance, bias auditing, and model registry.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Machine Learning Architect setting enterprise MLOps platform standards, regulatory compliance, and AI strategy.",
                "assessment_criteria": ["Comprehensive regulatory alignment and algorithmic fairness compliance", "Scalable multi-tenant MLOps platform architecture", "Measurable enterprise business value"],
                "evidence_of_proficiency": "Enterprise Machine Learning Strategy and Model Governance Policy Document.", "hours": 55.0
            }
        }
    },
    "S036": {
        "id": "S036",
        "name": "Apache Spark",
        "category": "Frameworks & Technologies",
        "definition": "Process large-scale datasets using distributed computing.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand Apache Spark architecture: Driver, Executors, SparkContext, and SparkSession.", "Load and inspect tabular datasets using Spark DataFrames (PySpark).", "Perform basic filtering, column selections, and sorting."],
                "concepts_and_subskills": ["Driver vs Worker nodes", "SparkSession initialization", "DataFrames vs RDDs", "DataFrame transformations (select, filter, where) vs actions (show, count, collect)", "Lazy evaluation concept"],
                "practical_exercises": [{"title": "PySpark Log Ingestion & Filtering", "description": "Initialize a SparkSession, load a 50MB web server log CSV into a DataFrame, and filter 404 status codes.", "task_type": "pyspark_basics"}],
                "expected_performance": "Writes basic PySpark scripts to load and filter datasets under supervision.",
                "assessment_criteria": ["Correct distinction between transformations and actions", "Clean SparkSession teardown", "Accurate filtering logic"],
                "evidence_of_proficiency": "Executed PySpark script with verified DataFrame output.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Aggregate and join large datasets using PySpark DataFrame API and Spark SQL.", "Apply built-in functions from pyspark.sql.functions (date parsing, string manipulation, math).", "Save processed data to Parquet and Delta formats with partitioning."],
                "concepts_and_subskills": ["groupBy, agg, and aggregate functions (count, sum, avg)", "DataFrame joins (inner, left, broadcast joins)", "pyspark.sql.functions library", "Writing Parquet files with partitionBy()", "Spark UI basic inspection"],
                "practical_exercises": [{"title": "Partitioned Analytical Aggregator", "description": "Join customer orders with product data in PySpark, compute monthly spend by region, and write output to partitioned Parquet files.", "task_type": "pyspark_aggregation"}],
                "expected_performance": "Autonomously joins and aggregates multi-million row datasets, saving partitioned Parquet outputs.",
                "assessment_criteria": ["Efficient join types avoiding Cartesian products", "Proper column partitioning avoiding small file problems", "Accurate aggregate outputs"],
                "evidence_of_proficiency": "PySpark script and verified partitioned Parquet directory structure.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Analyze Spark UI (Stages, Tasks, DAG visualization) to identify shuffle bottlenecks and data skew.", "Implement Broadcast Joins and custom repartitioning / coalesce strategies.", "Author PySpark User Defined Functions (UDFs) and Vectorized Pandas UDFs (Arrow-optimized)."],
                "concepts_and_subskills": ["Spark UI DAG visualization and shuffle read/write analysis", "Broadcast joins (broadcast())", "repartition() vs coalesce()", "Vectorized Pandas UDFs (pandas_udf, PyArrow)", "Window functions in PySpark (Window.partitionBy)"],
                "practical_exercises": [{"title": "Spark Shuffle Optimization & Vectorized UDF", "description": "Analyze a slow Spark job in Spark UI, eliminate costly shuffle by broadcasting a small dimension table, and accelerate custom math with Pandas UDFs.", "task_type": "shuffle_optimization"}],
                "expected_performance": "Diagnoses shuffle bottlenecks in Spark UI, applies broadcast joins, and authors vectorized UDFs.",
                "assessment_criteria": ["Demonstrated reduction in shuffle read/write bytes", "Elimination of task stragglers caused by data skew", "High-performance vectorized Pandas UDF implementation"],
                "evidence_of_proficiency": "Optimized PySpark script with Spark UI execution timeline comparison.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Tune Spark memory allocations (spark.executor.memory, memoryOverhead, spark.sql.shuffle.partitions).", "Build real-time streaming pipelines using Spark Structured Streaming with watermark windowing.", "Mitigate data skew using salting techniques and Adaptive Query Execution (AQE)."],
                "concepts_and_subskills": ["Spark Memory Management (Storage vs Execution memory)", "Adaptive Query Execution (AQE)", "Data skew salting techniques", "Structured Streaming (readStream, writeStream, checkpoints)", "Event-time watermarking and sliding windows"],
                "practical_exercises": [{"title": "Structured Streaming Pipeline with Watermarks", "description": "Construct a Spark Structured Streaming application consuming Kafka events, aggregating clickstream metrics over 10-minute watermarked windows.", "task_type": "streaming_pipeline"}],
                "expected_performance": "Engineers real-time streaming pipelines, tunes memory configurations, and solves complex data skew.",
                "assessment_criteria": ["Zero OutOfMemory (OOM) errors under peak load", "Stateful stream recovery verified from checkpoints", "Effective AQE partition coalescing"],
                "evidence_of_proficiency": "Spark Structured Streaming application code and cluster memory tuning configuration.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise distributed data compute platforms (Databricks / EMR / Spark on Kubernetes).", "Establish enterprise big data processing standards, cost governance, and security compliance.", "Direct modern lakehouse migration, serverless compute optimization, and petabyte-scale data infrastructure."],
                "concepts_and_subskills": ["Spark on Kubernetes / Databricks architecture", "Cluster autoscaling policies and spot instance management", "Enterprise Lakehouse integration (Delta Lake / Apache Iceberg)", "Big data governance and cost optimization"],
                "practical_exercises": [{"title": "Enterprise Distributed Spark Platform Blueprint", "description": "Architect a centralized Databricks/EMR processing platform processing 10TB daily with autoscaling spot instances and automated FinOps monitoring.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Big Data Architect establishing enterprise Spark platforms, cluster sizing, and lakehouse strategies.",
                "assessment_criteria": ["Scalable architecture handling petabyte workloads", "Significant infrastructure cost reduction using spot instances and autoscaling", "Comprehensive security and data governance compliance"],
                "evidence_of_proficiency": "Enterprise Big Data Platform Architecture Blueprint and Cluster Sizing Guide.", "hours": 50.0
            }
        }
    },
    "S049": {
        "id": "S049",
        "name": "jQuery",
        "category": "Frameworks & Technologies",
        "definition": "Manipulate the DOM and handle events using the jQuery library.",
        "levels": {
            1: {
                "learning_outcomes": ["Select DOM elements using basic jQuery selectors ($('#id'), $('.class'), $('tag')).", "Manipulate text, HTML, and CSS properties (.text(), .html(), .css(), .addClass()).", "Attach simple click and change event handlers using .on() and .click()."],
                "concepts_and_subskills": ["jQuery $ wrapper function", "Basic selectors", "DOM content manipulation (.html, .text, .val)", "CSS class manipulation (.addClass, .removeClass, .toggleClass)", "Basic event binding (.click, .on)"],
                "practical_exercises": [{"title": "Accordion & Dropdown Widget", "description": "Create an interactive FAQ accordion that expands and collapses sections using jQuery .slideToggle().", "task_type": "jquery_widget"}],
                "expected_performance": "Builds simple interactive UI widgets manipulating DOM and handling events using jQuery under supervision.",
                "assessment_criteria": ["Valid jQuery syntax without console errors", "Smooth UI toggle transitions", "Correct element selection"],
                "evidence_of_proficiency": "HTML page with functional jQuery DOM manipulation script.", "hours": 8.0
            },
            2: {
                "learning_outcomes": ["Perform asynchronous data fetching using jQuery AJAX ($.ajax, $.get, $.post, $.getJSON).", "Traverse DOM hierarchies safely (.parent(), .children(), .find(), .closest()).", "Implement event delegation on dynamically inserted elements ($(document).on('click', '.btn', ...))."],
                "concepts_and_subskills": ["jQuery AJAX methods and promise callbacks (.done, .fail, .always)", "DOM traversal (.closest, .find, .siblings)", "Event delegation for dynamic elements", "Form serialization (.serialize())"],
                "practical_exercises": [{"title": "Dynamic AJAX Search & Results Table", "description": "Build an AJAX search input that queries an endpoint and appends dynamic table rows with event-delegated action buttons.", "task_type": "ajax_app"}],
                "expected_performance": "Autonomously builds AJAX-driven interfaces and utilizes event delegation on dynamic elements.",
                "assessment_criteria": ["Clean AJAX error handling with user feedback", "Reliable event delegation on newly appended nodes", "Proper DOM traversal avoiding global lookups"],
                "evidence_of_proficiency": "Working web page with jQuery AJAX integration and dynamic event handling.", "hours": 15.0
            },
            3: {
                "learning_outcomes": ["Author custom reusable jQuery plugins ((function($){ $.fn.pluginName = ... })(jQuery)).", "Optimize jQuery selector performance: caching selectors and minimizing DOM reflows.", "Coordinate complex UI animations using jQuery queueing (.animate(), .stop(), .delay())."],
                "concepts_and_subskills": ["jQuery Plugin development pattern ($.fn)", "Selector caching ($el = $(...))", "Animation queues and chaining", "Custom events ($.trigger, $.on)", "Legacy browser compatibility handling"],
                "practical_exercises": [{"title": "Custom Modal Window Plugin", "description": "Develop a lightweight, configurable jQuery modal dialog plugin with options for backdrop dismissal and animation speed.", "task_type": "jquery_plugin"}],
                "expected_performance": "Authors custom jQuery plugins and optimizes selector caching to avoid unnecessary DOM queries.",
                "assessment_criteria": ["Clean chainable plugin API returning this", "Zero memory leaks in event unbinding upon destroy", "Smooth hardware-accelerated animations"],
                "evidence_of_proficiency": "Tested custom jQuery plugin script with documentation and usage examples.", "hours": 22.0
            },
            4: {
                "learning_outcomes": ["Profile and eliminate memory leaks from orphaned jQuery event listeners and data caches ($.data).", "Migrate legacy jQuery codebases to modern Vanilla JavaScript (document.querySelector, fetch).", "Isolate jQuery plugins within modern React / Vue single-page applications."],
                "concepts_and_subskills": ["jQuery memory internals ($.cache, event cleanup)", "Modernization patterns (replacing $.ajax with fetch, replacing selectors with querySelector)", "Wrapping legacy jQuery in React useEffect", "Performance profiling and reflow minimization"],
                "practical_exercises": [{"title": "Legacy jQuery Modernization Refactor", "description": "Audit a 2,000-line legacy jQuery script, eliminate memory leaks, and refactor 80% to native Vanilla JavaScript ES6+.", "task_type": "legacy_refactor"}],
                "expected_performance": "Diagnoses jQuery memory leaks, wraps plugins in modern frameworks, and executes migration to native web APIs.",
                "assessment_criteria": ["Measurable reduction in memory footprint", "Flawless behavioral parity after Vanilla JS refactoring", "Safe lifecycle cleanup inside modern SPA frameworks"],
                "evidence_of_proficiency": "Refactored codebase demonstrating transition from jQuery to modern standard JavaScript.", "hours": 30.0
            },
            5: {
                "learning_outcomes": ["Lead enterprise legacy web modernization programs decommissioning jQuery across enterprise applications.", "Establish frontend technical debt remediation policies and transition roadmaps to modern frameworks.", "Audit enterprise applications for legacy jQuery security vulnerabilities (CVE prototype pollution)."],
                "concepts_and_subskills": ["Enterprise frontend modernization strategy", "Decommissioning legacy web dependencies", "Security vulnerability remediation in legacy libraries", "Modern web platform standardization"],
                "practical_exercises": [{"title": "Enterprise jQuery Decommissioning Strategy", "description": "Formulate a comprehensive audit and migration plan removing legacy jQuery across 40 enterprise customer-facing portals.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Web Architect directing legacy frontend modernization and the complete retirement of outdated client libraries.",
                "assessment_criteria": ["100% elimination of legacy jQuery security vulnerabilities", "Significant page load acceleration", "Seamless migration roadmap with zero business downtime"],
                "evidence_of_proficiency": "Enterprise Frontend Modernization Strategy and jQuery Retirement Roadmap.", "hours": 40.0
            }
        }
    },
    "S054": {
        "id": "S054",
        "name": "AngularJS (1.x)",
        "category": "Frameworks & Technologies",
        "definition": "Build web applications in AngularJS 1.x, whose long-term support ended in December 2021.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand AngularJS architecture: two-way data binding, scope ($scope), and controllers.", "Use built-in directives: ng-model, ng-repeat, ng-if, ng-show, and ng-click.", "Render data bindings using double curly brace expressions ({{ expression }})."],
                "concepts_and_subskills": ["$scope and controller hierarchy", "ng-app, ng-controller", "Directives (ng-model, ng-repeat, ng-click)", "Double curly expressions", "AngularJS EOL timeline (Dec 2021)"],
                "practical_exercises": [{"title": "Legacy AngularJS CRUD Table", "description": "Build an AngularJS 1.x controller and view displaying a list of records with ng-repeat and real-time filtering.", "task_type": "angularjs_view"}],
                "expected_performance": "Maintains simple AngularJS views and controllers under legacy maintenance constraints.",
                "assessment_criteria": ["Valid AngularJS syntax without template errors", "Accurate two-way data binding", "Proper $scope variable initialization"],
                "evidence_of_proficiency": "Working AngularJS 1.x view and controller files.", "hours": 8.0
            },
            2: {
                "learning_outcomes": ["Organize business logic into Services, Factories, and Providers.", "Fetch remote data using $http with promise resolution.", "Manage application routing using ngRoute or UI-Router ($stateProvider)."],
                "concepts_and_subskills": ["Factories vs Services vs Providers", "$http service and interceptors", "UI-Router nested states and views", "$scope.$watch and $scope.$digest cycle basics", "Custom filters"],
                "practical_exercises": [{"title": "UI-Router Master-Detail Flow", "description": "Construct a multi-view application using UI-Router with an $http factory fetching customer records and displaying detail states.", "task_type": "angularjs_app"}],
                "expected_performance": "Autonomously maintains modular AngularJS applications using services and state-based routing.",
                "assessment_criteria": ["Clean separation of UI logic from $http service calls", "Proper UI-Router state definitions", "Safe dependency injection preventing minification issues"],
                "evidence_of_proficiency": "Multi-view AngularJS 1.x application with custom factory and routing.", "hours": 15.0
            },
            3: {
                "learning_outcomes": ["Author custom directives with isolated scopes (scope: { ... }), link functions, and transclusion.", "Optimize the $digest cycle: throttle watchers and avoid $scope.$apply() collisions ($timeout vs $applyAsync).", "Write unit tests for controllers and directives using Karma and Jasmine."],
                "concepts_and_subskills": ["Directive Definition Object (DDO: restrict, scope, link, compile, transclude)", "Isolated scope bindings (@, =, &)", "$digest cycle optimization and $$phase inspection", "Karma test runner and Jasmine specs", "$httpBackend mocking"],
                "practical_exercises": [{"title": "Custom Component Directive & Jasmine Test Suite", "description": "Build an isolated-scope date-picker directive with a link function, and write complete Jasmine unit tests with $httpBackend.", "task_type": "directive_and_tests"}],
                "expected_performance": "Designs complex custom directives, unit tests components, and optimizes $digest cycle performance.",
                "assessment_criteria": ["Proper isolated scope property bindings", "Zero '$apply already in progress' errors", "Complete Jasmine test coverage"],
                "evidence_of_proficiency": "Custom directive source code with passing Karma/Jasmine test suite.", "hours": 25.0
            },
            4: {
                "learning_outcomes": ["Refactor legacy $scope controllers to Component Architecture (.component()) in preparation for migration.", "Implement hybrid migration architectures running AngularJS and modern Angular / React side-by-side (ngUpgrade).", "Mitigate security vulnerabilities in unmaintained AngularJS runtimes."],
                "concepts_and_subskills": ["Component-based AngularJS (.component())", "ngUpgrade hybrid architecture ($injector bridging)", "Security patching (XSS mitigation in expressions)", "Memory leak elimination ($destroy event handling)"],
                "practical_exercises": [{"title": "ngUpgrade Hybrid Migration Setup", "description": "Configure an ngUpgrade hybrid application bootstrap running an AngularJS 1.x view alongside a modern Angular component.", "task_type": "hybrid_migration"}],
                "expected_performance": "Architects hybrid migration bridges (ngUpgrade), modernizes controllers, and secures legacy codebases.",
                "assessment_criteria": ["Seamless state and service sharing across hybrid boundary", "Zero regression in legacy functionality during co-existence", "Clean unmounting of directives on route change"],
                "evidence_of_proficiency": "Operational hybrid application running AngularJS and modern components simultaneously.", "hours": 35.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise decommissioning and complete modernization of mission-critical AngularJS platforms.", "Eliminate enterprise security, compliance, and regulatory liabilities associated with unsupported runtimes.", "Establish corporate engineering modernization roadmaps and transition milestones."],
                "concepts_and_subskills": ["Enterprise technical debt retirement", "Full-scale application rewrite and strangler fig pattern", "Cybersecurity risk governance for EOL software", "Executive stakeholder communication and migration budgeting"],
                "practical_exercises": [{"title": "Enterprise AngularJS Modernization Blueprint", "description": "Formulate a comprehensive modernization roadmap migrating a large enterprise portal off AngularJS 1.x to modern React/Angular.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Executive Engineering Architect directing enterprise application modernization and the complete retirement of AngularJS.",
                "assessment_criteria": ["100% elimination of EOL framework security vulnerabilities", "Comprehensive risk-managed migration strategy", "Successful delivery of modern replacement platforms"],
                "evidence_of_proficiency": "Enterprise AngularJS Decommissioning Strategy Document and Architecture Blueprint.", "hours": 45.0
            }
        }
    },
    "S055": {
        "id": "S055",
        "name": "Hadoop MapReduce",
        "category": "Frameworks & Technologies",
        "definition": "Write MapReduce jobs to process data on Hadoop clusters.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the Hadoop ecosystem: HDFS (NameNode, DataNode) and MapReduce paradigm (Map, Shuffle, Reduce).", "Navigate HDFS using command-line tools (hdfs dfs -ls, -cat, -put, -get).", "Execute compiled MapReduce jar jobs on a Hadoop cluster."],
                "concepts_and_subskills": ["HDFS architecture (Blocks, Replication, NameNode)", "MapReduce paradigm (Key-Value pairs)", "hdfs dfs CLI commands", "hadoop jar execution syntax", "Hadoop JobTracker / YARN overview"],
                "practical_exercises": [{"title": "HDFS Ingestion & WordCount Job Execution", "description": "Upload a text dataset to HDFS and execute the canonical WordCount MapReduce job, inspecting output in HDFS.", "task_type": "mapreduce_run"}],
                "expected_performance": "Interacts with HDFS filesystems and runs pre-packaged MapReduce jobs under supervision.",
                "assessment_criteria": ["Accurate HDFS file operations", "Successful job completion in YARN logs", "Verification of output part files"],
                "evidence_of_proficiency": "HDFS command history and output files demonstrating successful job execution.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Author custom Mapper and Reducer classes in Java extending org.apache.hadoop.mapreduce.", "Configure driver jobs: JobConf, InputFormat, OutputFormat, and Writable data types.", "Implement custom Combiners to perform local aggregation and reduce network shuffle traffic."],
                "concepts_and_subskills": ["Mapper and Reducer base classes", "Hadoop Writable types (Text, IntWritable, LongWritable)", "Combiner implementation for map-side reduction", "FileInputFormat and FileOutputFormat", "YARN ResourceManager and NodeManager"],
                "practical_exercises": [{"title": "Custom Log Aggregator with Combiner", "description": "Write a Java MapReduce job with a custom Combiner to parse web server access logs and calculate total bandwidth by IP address.", "task_type": "java_mapreduce"}],
                "expected_performance": "Autonomously writes Java MapReduce programs with custom Mappers, Reducers, and Combiners.",
                "assessment_criteria": ["Correct Java typing with Hadoop Writables", "Combiner reducing network shuffle volume", "Clean driver configuration"],
                "evidence_of_proficiency": "Compiled Java MapReduce source repository with verified cluster execution output.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Implement advanced MapReduce patterns: Secondary Sort, Inverted Index, and Custom Partitioners.", "Perform Map-side Joins using Distributed Cache and Reduce-side Joins for large datasets.", "Tune MapReduce memory configurations (mapreduce.map.memory.mb, mapreduce.reduce.memory.mb)."],
                "concepts_and_subskills": ["Custom Partitioner (HashPartitioner overrides)", "Secondary Sorting using custom WritableComparable and GroupComparator", "Distributed Cache for map-side lookups", "YARN memory container tuning", "Handling data skew in reducers"],
                "practical_exercises": [{"title": "Secondary Sort & Map-Side Join Pipeline", "description": "Build an advanced MapReduce job implementing secondary sorting on composite keys and broadcasting a lookup table via Distributed Cache.", "task_type": "advanced_mapreduce"}],
                "expected_performance": "Develops advanced MapReduce patterns, custom partitioners, and tunes YARN memory containers.",
                "assessment_criteria": ["Flawless composite key ordering in Secondary Sort", "Zero container OOM errors under heavy data volumes", "Effective map-side join execution"],
                "evidence_of_proficiency": "Advanced Java MapReduce codebase with test dataset validation report.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Diagnose cluster execution bottlenecks: identify straggler tasks, speculative execution tuning, and JVM reuse.", "Modernize and migrate legacy MapReduce workflows to Apache Spark or cloud-native engines.", "Manage cluster hardware sizing, HDFS NameNode memory limits, and small file problem remediation (HAR / SequenceFiles)."],
                "concepts_and_subskills": ["MapReduce speculative execution tuning", "Small files problem & SequenceFile compaction", "Translating MapReduce logic to Spark RDD/DataFrame", "YARN capacity scheduler and queue management", "HDFS block sizing and NameNode heap analysis"],
                "practical_exercises": [{"title": "Legacy MapReduce to Spark Modernization", "description": "Profile an expensive 4-hour MapReduce batch job, refactor the business logic to PySpark, reducing execution time to 18 minutes.", "task_type": "modernization_project"}],
                "expected_performance": "Diagnoses low-level YARN bottlenecks and executes migration of legacy MapReduce jobs to Apache Spark.",
                "assessment_criteria": ["Demonstrated >10x speedup in Spark migration", "Complete numerical and analytical parity", "Elimination of HDFS small-file pressure"],
                "evidence_of_proficiency": "Modernization audit report comparing MapReduce vs Spark performance and resource utilization.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise legacy on-premises Hadoop decommissioning and cloud data lakehouse migration.", "Direct corporate data platform modernization from Cloudera/Hortonworks to cloud data platforms.", "Govern data retention, compliance, and multi-petabyte HDFS migration to cloud object storage (S3 / GCS)."],
                "concepts_and_subskills": ["Enterprise Hadoop decommissioning roadmap", "Multi-petabyte HDFS to cloud object storage migration (DistCp / cloud transfer tools)", "Total Cost of Ownership (TCO) reduction modeling", "Big data governance and modern lakehouse architecture"],
                "practical_exercises": [{"title": "Enterprise Hadoop Decommissioning & Cloud Migration Plan", "description": "Architect the migration and decommissioning of a 200-node on-premises Hadoop cluster to AWS EMR/Databricks, saving $2M annually.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Big Data Architect directing enterprise Hadoop retirement and modern cloud lakehouse transition.",
                "assessment_criteria": ["Seamless migration of multi-petabyte datasets without data loss", "Massive infrastructure and maintenance cost reduction", "Zero disruption to downstream corporate reporting"],
                "evidence_of_proficiency": "Enterprise Hadoop Retirement Strategy Document and Cloud Data Migration Blueprint.", "hours": 50.0
            }
        }
    },
    "S058": {
        "id": "S058",
        "name": "dbt (data build tool)",
        "category": "Frameworks & Technologies",
        "definition": "Develop version-controlled, tested SQL transformations inside the data warehouse.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the dbt transformation workflow: models, sources, and the ref() function.", "Initialize dbt projects, configure dbt_project.yml, and connection profiles (profiles.yml).", "Build and run basic SQL models using dbt run and dbt test."],
                "concepts_and_subskills": ["dbt core concepts (T in ELT)", "dbt_project.yml and profiles.yml", "Model creation (.sql) and the ref() function", "dbt run and dbt test commands", "Source declarations in YAML"],
                "practical_exercises": [{"title": "First dbt Model & Test Suite", "description": "Create a dbt staging model referencing a raw source table, configure unique and not_null tests, and execute dbt build.", "task_type": "dbt_project"}],
                "expected_performance": "Builds basic dbt staging models with lineage references and executes schema tests under guidance.",
                "assessment_criteria": ["All dbt schema tests pass", "Clean DAG lineage established via ref()", "No hardcoded table names in SQL queries"],
                "evidence_of_proficiency": "Functional dbt project repository with passing schema tests.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Structure multi-layered dimensional data models (Staging, Intermediate, Marts).", "Configure materialization strategies: view, table, and ephemeral in dbt_project.yml.", "Implement generic and custom data tests: unique, not_null, accepted_values, relationships."],
                "concepts_and_subskills": ["Medallion / 3-layer architecture (stg_, int_, fct_, dim_)", "Materialization configurations (view, table, incremental, ephemeral)", "Testing framework (generic tests, singular tests in tests/)", "dbt docs generate and docs serve", "Jinja templating basics (variables, if-else)"],
                "practical_exercises": [{"title": "Multi-Layer Marts Pipeline with Relationship Tests", "description": "Build an end-to-end dbt project with staging views, intermediate join tables, and a final dimensional mart with foreign key relationship tests.", "task_type": "marts_pipeline"}],
                "expected_performance": "Autonomously builds 3-layer dbt architectures with materializations and comprehensive tests.",
                "assessment_criteria": ["Strict adherence to dbt naming and folder conventions", "Comprehensive test coverage across key relationships", "Clean documentation generated via dbt docs"],
                "evidence_of_proficiency": "dbt repository with documented lineage graph and passing test suite.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Develop high-performance Incremental Models with custom unique_key and merge strategies.", "Author reusable Jinja macros, custom generic tests, and leverage packages (dbt-utils, dbt-expectations).", "Implement Snapshots to capture Slowly Changing Dimensions (SCD Type 2) automatically."],
                "concepts_and_subskills": ["Incremental materialization (is_incremental(), unique_key, incremental_strategy)", "SCD Type 2 Snapshots (check vs timestamp strategy)", "Jinja macro development in macros/", "dbt packages (dbt-utils, codegen)", "Hooks (pre-hook, post-hook) and grants"],
                "practical_exercises": [{"title": "Incremental Ingestion & SCD Type 2 Snapshots", "description": "Configure an incremental model processing only new events, alongside an automated snapshot tracking customer address changes over time.", "task_type": "incremental_dbt"}],
                "expected_performance": "Designs incremental models, authors reusable Jinja macros, and implements SCD Type 2 snapshots.",
                "assessment_criteria": ["Incremental runs process only delta data without full table scans", "Snapshots accurately record valid_from and valid_to timestamps", "Reusable macros eliminating boilerplate SQL"],
                "evidence_of_proficiency": "dbt repository featuring incremental models, custom macros, and verified snapshots.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Optimize dbt execution speed in large projects (1,000+ models) using state-based builds (dbt build --select state:modified+).", "Configure CI/CD pipelines in dbt Cloud / GitHub Actions with slim CI and automated PR environments.", "Implement dbt Semantic Layer and Metrics for standardized enterprise metric definitions."],
                "concepts_and_subskills": ["State-based execution (dbt compile --defer, state:modified+)", "Slim CI automation in CI/CD pipelines", "dbt Semantic Layer & MetricFlow definitions", "Query optimization and warehouse compute profiling", "dbt mesh / multi-project collaboration"],
                "practical_exercises": [{"title": "Slim CI Pipeline & Semantic Layer Metric Model", "description": "Build a GitHub Actions CI pipeline running only modified models and tests against deferred production state, and define standard ARR metrics in Semantic Layer.", "task_type": "ci_and_semantic"}],
                "expected_performance": "Optimizes large-scale dbt compilation, implements slim CI pipelines, and configures the Semantic Layer.",
                "assessment_criteria": ["Slim CI cuts build times by >80% on PR checks", "Semantic Layer metrics deliver consistent values across BI tools", "Zero schema regressions reaching production"],
                "evidence_of_proficiency": "CI workflow configuration, benchmark metrics, and Semantic Layer definition files.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise dbt Mesh multi-project architectures across decentralized domain teams.", "Establish organization-wide analytics engineering standards, code review gates, and governance policies.", "Govern data contracts (dbt model contracts) and cross-project public model interfaces."],
                "concepts_and_subskills": ["dbt Mesh (cross-project ref, public models, contract enforcement)", "Model Contracts (enforcing types, nullability, breaking change detection)", "Data governance and column-level lineage integration", "Enterprise analytics engineering operating model"],
                "practical_exercises": [{"title": "Enterprise dbt Mesh Architecture Blueprint", "description": "Architect a multi-project dbt Mesh topology with strict model contracts, shared platform macros, and cross-project lineage for an enterprise with 5 domains.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Analytics Engineer setting enterprise dbt Mesh architecture, data contracts, and governance standards.",
                "assessment_criteria": ["Enforced data contracts preventing breaking changes downstream", "Clear domain ownership and boundary segregation", "Enterprise-wide analytics engineering consistency"],
                "evidence_of_proficiency": "Enterprise Analytics Engineering Governance Blueprint and dbt Mesh Specification.", "hours": 50.0
            }
        }
    },
    "S059": {
        "id": "S059",
        "name": "Retrieval-Augmented Generation Applications",
        "category": "Frameworks & Technologies",
        "definition": "Build LLM applications that ground answers in retrieved enterprise documents.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand core RAG architecture: document chunking, embeddings, vector search, and LLM prompt augmentation.", "Generate text embeddings using OpenAI or HuggingFace sentence-transformers.", "Perform basic semantic similarity searches against an in-memory vector store."],
                "concepts_and_subskills": ["RAG workflow (Ingest -> Embed -> Index -> Retrieve -> Generate)", "Text chunking strategies (fixed-size, sentence-aware)", "Vector embeddings & cosine similarity", "Basic vector search (Chroma / FAISS)", "Augmented prompt templating"],
                "practical_exercises": [{"title": "Local FAQ Document RAG Pipeline", "description": "Chunk a 10-page employee handbook PDF, generate vector embeddings, and retrieve the top-3 matching chunks to answer user questions with an LLM.", "task_type": "rag_basics"}],
                "expected_performance": "Builds basic retrieval-augmented pipelines retrieving relevant chunks to answer user questions under supervision.",
                "assessment_criteria": ["Chunks retain semantic context without broken sentences", "Retrieved chunks are relevant to the query", "LLM answers truthfully based on retrieved context"],
                "evidence_of_proficiency": "Executable Python RAG script querying local documents and returning grounded answers.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Implement production document ingestion pipelines parsing diverse formats (PDFs, DOCX, Markdown, HTML).", "Connect to managed vector databases (Pinecone, Qdrant, Milvus, pgvector).", "Implement metadata filtering to scope retrievals by document date, tenant, and department."],
                "concepts_and_subskills": ["Document loaders and text splitters (RecursiveCharacterTextSplitter)", "Managed vector databases (pgvector / Pinecone / Qdrant)", "Metadata payload filtering alongside vector search", "Conversation memory & multi-turn RAG (chat history context)", "Token count management"],
                "practical_exercises": [{"title": "Multi-Tenant Documentation Search with pgvector", "description": "Build an ingestion pipeline storing company documentation in PostgreSQL with pgvector, querying with cosine distance and department metadata filters.", "task_type": "pgvector_pipeline"}],
                "expected_performance": "Autonomously builds production document ingestion pipelines with managed vector stores and metadata filtering.",
                "assessment_criteria": ["Accurate metadata filtering isolating tenant documents", "Clean document parsing without lost formatting or tables", "Robust multi-turn conversational responses"],
                "evidence_of_proficiency": "Tested Python RAG service with PostgreSQL pgvector integration and test suite.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Implement Hybrid Search combining dense semantic embeddings and sparse keyword search (BM25 / SPLADE).", "Integrate Cross-Encoder Rerankers (Cohere Rerank / BGE-Reranker) to boost top-k retrieval precision.", "Build advanced chunking pipelines: Parent-Document Retrieval, Sentence-Window Retrieval, and semantic chunking."],
                "concepts_and_subskills": ["Hybrid Search (Reciprocal Rank Fusion - RRF)", "Dense vs Sparse retrieval (BM25)", "Cross-Encoder Re-ranking", "Advanced chunking (Parent-Child, Window retrieval)", "Query transformation (HyDE - Hypothetical Document Embeddings, Multi-query expansion)"],
                "practical_exercises": [{"title": "Hybrid Search with Cohere Re-Ranking", "description": "Construct an enterprise search pipeline combining BM25 keyword matching and vector search with Reciprocal Rank Fusion and a cross-encoder reranker.", "task_type": "advanced_retrieval"}],
                "expected_performance": "Designs hybrid search pipelines with cross-encoder rerankers and advanced query transformations.",
                "assessment_criteria": ["Measurable improvement in retrieval Recall@5 and Precision@5", "Effective handling of technical acronyms via sparse search", "Clean query expansion handling ambiguous inputs"],
                "evidence_of_proficiency": "Advanced RAG retrieval module with benchmarked retrieval evaluation metrics.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Evaluate RAG quality quantitatively using evaluation frameworks (Ragas: Faithfulness, Answer Relevance, Context Precision, Context Recall).", "Implement agentic RAG with query routing, self-correction, and fallback retrieval strategies (Self-RAG / Corrective RAG).", "Mitigate hallucinations using strict grounding guardrails and citation attribution."],
                "concepts_and_subskills": ["Ragas / TruLens evaluation frameworks", "Self-RAG and Corrective RAG (CRAG) patterns", "Fine-tuning embedding models for proprietary domains", "Citation extraction and exact span attribution", "Graph RAG (Knowledge Graph entity integration)"],
                "practical_exercises": [{"title": "Self-Corrective RAG with Ragas Evaluation", "description": "Build an agentic RAG service that evaluates whether retrieved documents are sufficient, triggers web fallback if needed, and benchmarks quality in Ragas.", "task_type": "agentic_rag"}],
                "expected_performance": "Engineers self-correcting agentic RAG architectures and runs automated quantitative evaluation benchmarks.",
                "assessment_criteria": ["Ragas Faithfulness and Context Precision scores >85%", "Accurate inline citations linked to source document spans", "Reliable automated fallback on ambiguous retrieval"],
                "evidence_of_proficiency": "Evaluated RAG platform codebase with automated Ragas benchmark reports.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-scale RAG platforms across millions of internal documents with strict role-based access control (ACLs).", "Establish enterprise AI privacy guardrails, DLP document redaction, and regulatory compliance.", "Govern enterprise knowledge freshness, automated index updates, and multi-model routing."],
                "concepts_and_subskills": ["Enterprise document ACL enforcement at vector retrieval time", "Zero-trust RAG architecture and confidential computing", "Real-time index synchronization and document versioning", "Multi-modal RAG (charts, images, diagrams)"],
                "practical_exercises": [{"title": "Enterprise Secure RAG Platform Architecture", "description": "Architect an enterprise knowledge retrieval platform indexing 5 million documents, enforcing Active Directory ACLs at query time with zero PII leakage.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal AI Architect setting enterprise RAG architecture, vector search infrastructure, and security compliance.",
                "assessment_criteria": ["100% enforcement of document access control lists", "Sub-second end-to-end response times across millions of records", "Comprehensive security and regulatory sign-off"],
                "evidence_of_proficiency": "Enterprise RAG Architecture Strategy Blueprint and Security Specification.", "hours": 50.0
            }
        }
    },
    "S060": {
        "id": "S060",
        "name": "Data Lakehouse Table Formats (Iceberg / Delta Lake)",
        "category": "Frameworks & Technologies",
        "definition": "Manage analytical tables using open lakehouse formats such as Apache Iceberg or Delta Lake.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand open table format principles: ACID transactions on top of cloud object storage.", "Create, read, and append data to Iceberg / Delta Lake tables using PySpark or DuckDB.", "Inspect table metadata and snapshot logs."],
                "concepts_and_subskills": ["Data Lake vs Data Warehouse vs Lakehouse", "ACID transactions on object storage", "Parquet data files + Metadata files (Manifests, Transaction Log)", "Creating Delta / Iceberg tables", "Basic table reading and writing"],
                "practical_exercises": [{"title": "First Delta Lake / Iceberg Table Creation", "description": "Create a Delta Lake table on local storage using PySpark, append transactions, and inspect the _delta_log directory.", "task_type": "lakehouse_basics"}],
                "expected_performance": "Creates and writes to open table formats, understanding basic metadata structures under guidance.",
                "assessment_criteria": ["Valid table creation with ACID transaction guarantees", "Accurate data appending without corruption", "Clean metadata inspection"],
                "evidence_of_proficiency": "PySpark script creating an open table format with verified metadata directory.", "hours": 12.0
            },
            2: {
                "learning_outcomes": ["Perform schema evolution (adding, dropping, and renaming columns) without rewriting underlying Parquet files.", "Execute Time Travel queries to query past snapshots or revert accidental deletes.", "Perform atomic MERGE operations (Upserts / CDC processing)."],
                "concepts_and_subskills": ["Schema evolution and schema enforcement", "Time Travel (RESTORE, VERSION AS OF, TIMESTAMP AS OF)", "MERGE INTO statements (Upserts)", "VACUUM and retention period management", "Catalog integration basics"],
                "practical_exercises": [{"title": "Time Travel & Atomic Upsert Pipeline", "description": "Execute a MERGE INTO operation updating customer records, demonstrate schema evolution adding a column, and query a prior state using Time Travel.", "task_type": "lakehouse_operations"}],
                "expected_performance": "Autonomously performs atomic merges, schema evolution, and Time Travel queries on lakehouse tables.",
                "assessment_criteria": ["Flawless atomic upserts without duplicate records", "Successful schema evolution without data loss", "Accurate Time Travel query execution"],
                "evidence_of_proficiency": "Validated PySpark script performing atomic merges and Time Travel comparisons.", "hours": 20.0
            },
            3: {
                "learning_outcomes": ["Optimize table performance: compaction of small files (OPTIMIZE / bin-packing) and multi-dimensional Z-Ordering.", "Implement partition evolution in Apache Iceberg without rewriting legacy partitions.", "Manage table maintenance automation: snapshots cleanup, manifest rewriting, and orphan file removal."],
                "concepts_and_subskills": ["File compaction (OPTIMIZE, bin-packing)", "Z-Ordering for multi-column clustering", "Apache Iceberg Partition Evolution (Hidden Partitioning)", "Table maintenance (expire snapshots, remove orphan files)", "Copy-on-Write vs Merge-on-Read strategies"],
                "practical_exercises": [{"title": "Iceberg Partition Evolution & Compaction Pipeline", "description": "Configure an Iceberg table, perform partition evolution from day to hour, and build an automated compaction job eliminating small files.", "task_type": "compaction_and_partitioning"}],
                "expected_performance": "Tunes lakehouse table layouts, implements partition evolution, and automates maintenance tasks.",
                "assessment_criteria": ["Elimination of small file overhead verified via file counts", "Optimal Z-Order clustering accelerating query scans", "Clean snapshot expiration without dangling files"],
                "evidence_of_proficiency": "Automated lakehouse maintenance pipeline script with before/after query speed comparisons.", "hours": 30.0
            },
            4: {
                "learning_outcomes": ["Implement Row-Level and Column-Level Deletion strategies (Position deletes, Equality deletes, Deletion Vectors).", "Integrate open table formats across multi-engine architectures (Spark, Snowflake, Trino/Presto, DuckDB).", "Manage catalog architectures: Project Polaris / Unity Catalog / AWS Glue / Nessie for Git-like table branching."],
                "concepts_and_subskills": ["Deletion Vectors vs Position Deletes", "Multi-engine interop (Trino querying Delta/Iceberg tables)", "Open Lakehouse Catalogs (Polaris, Unity Catalog, Nessie)", "Table branching and tagging (Git-like branches on data tables)", "Concurrency control (Optimistic Concurrency Control - OCC conflicts)"],
                "practical_exercises": [{"title": "Multi-Engine Interoperability & Catalog Branching", "description": "Set up a Nessie/Polaris catalog, create a feature branch on an Iceberg table, perform data validation in Trino, and merge atomically to main.", "task_type": "catalog_branching"}],
                "expected_performance": "Architects multi-engine lakehouse access, data table branching, and resolves concurrency conflicts.",
                "assessment_criteria": ["Seamless query execution across Trino and Spark engines", "Successful table branch creation and atomic catalog merge", "Minimal OCC conflict overhead"],
                "evidence_of_proficiency": "Multi-engine lakehouse deployment repository with automated branch and test pipeline.", "hours": 40.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise open lakehouse storage platforms across multi-petabyte datasets, avoiding vendor lock-in.", "Establish enterprise lakehouse governance, data sharing (Delta Sharing / Iceberg REST Catalog), and security.", "Govern corporate analytical storage modernization, cost optimization, and multi-cloud resilience."],
                "concepts_and_subskills": ["Enterprise Open Lakehouse Strategy", "Delta Sharing / Iceberg REST Catalog specification", "Zero-copy data sharing across multi-cloud regions", "FinOps storage optimization and cold-tier archiving"],
                "practical_exercises": [{"title": "Enterprise Open Lakehouse Blueprint & Migration Strategy", "description": "Architect an enterprise open lakehouse replacing proprietary storage with Apache Iceberg / Delta Lake across 10PB of corporate data.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Data Platform Architect setting enterprise open table format standards, governance, and lakehouse strategy.",
                "assessment_criteria": ["Complete independence from proprietary warehouse formats", "Multi-engine interoperability across all analytical tools", "Substantial storage and compute TCO cost reductions"],
                "evidence_of_proficiency": "Enterprise Open Lakehouse Architecture Blueprint and Data Governance Strategy Document.", "hours": 50.0
            }
        }
    },
    "S061": {
        "id": "S061",
        "name": "OpenTelemetry",
        "category": "Frameworks & Technologies",
        "definition": "Instrument services to emit traces, metrics and logs using OpenTelemetry.",
        "levels": {
            1: {
                "learning_outcomes": ["Understand the three pillars of observability: Traces, Metrics, and Logs.", "Enable OpenTelemetry automatic instrumentation in Python / Node.js services.", "Export telemetry to standard output and local Jaeger instances."],
                "concepts_and_subskills": ["Traces, Spans, Metrics, and Logs overview", "OpenTelemetry (OTel) architecture: API, SDK, Collector", "Zero-code auto-instrumentation (opentelemetry-instrument)", "Exporting to local Jaeger / Prometheus", "Span attributes and trace IDs"],
                "practical_exercises": [{"title": "Auto-Instrumented Web Service", "description": "Run a Python/Node.js web service with OTel auto-instrumentation, execute sample requests, and view distributed traces in Jaeger.", "task_type": "otel_basics"}],
                "expected_performance": "Enables auto-instrumentation and inspects distributed trace spans in local visualization tools.",
                "assessment_criteria": ["Successful span emission without application crashes", "Accurate trace propagation across endpoints", "Proper Jaeger visualization"],
                "evidence_of_proficiency": "Running auto-instrumented application with exported trace waterfall screenshot.", "hours": 10.0
            },
            2: {
                "learning_outcomes": ["Implement manual OpenTelemetry instrumentation: create custom Spans, add Span Attributes, Events, and Status codes.", "Configure the OpenTelemetry Collector: Receivers, Processors, and Exporters (OTLP).", "Record custom metrics: Counters, UpDownCounters, and Histograms."],
                "concepts_and_subskills": ["Manual Tracer and Meter instantiation", "Custom Spans, Attributes, Events, and Exception recording", "OpenTelemetry Collector pipeline configuration (YAML)", "OTLP protocol (gRPC / HTTP)", "Metric types (Counter, Histogram, Gauge)"],
                "practical_exercises": [{"title": "Manual Tracing & OTel Collector Pipeline", "description": "Add manual span instrumentation to a business-critical function, track execution latency with a Histogram, and route via an OTel Collector.", "task_type": "manual_instrumentation"}],
                "expected_performance": "Autonomously authors custom spans, records exceptions, and configures OTel Collector pipelines.",
                "assessment_criteria": ["Accurate span nesting and timing", "Clean exception recording without lost stack traces", "Properly configured OTel Collector pipeline"],
                "evidence_of_proficiency": "Instrumented application codebase and verified otel-collector-config.yaml.", "hours": 18.0
            },
            3: {
                "learning_outcomes": ["Manage distributed trace context propagation across HTTP (W3C TraceContext) and message queues (Kafka, SQS).", "Implement OpenTelemetry sampling strategies (Tail-based vs Head-based sampling, probabilistic sampling).", "Enforce OpenTelemetry Semantic Conventions for database queries, HTTP routes, and RPC calls."],
                "concepts_and_subskills": ["W3C TraceContext headers (traceparent, tracestate)", "Context injection and extraction in async message headers", "Sampling strategies (Head-based, Tail-based sampling in Collector)", "OpenTelemetry Semantic Conventions", "Trace-to-metrics correlation"],
                "practical_exercises": [{"title": "Asynchronous Trace Propagation & Tail Sampling", "description": "Propagate W3C trace context through a Kafka message bus, and configure tail-based sampling in the Collector to retain 100% of errors and 5% of healthy traces.", "task_type": "distributed_tracing"}],
                "expected_performance": "Propagates trace contexts across asynchronous messaging and configures intelligent tail-based sampling.",
                "assessment_criteria": ["Unbroken end-to-end trace waterfalls across distributed microservices", "Tail-based sampling capturing all errors while optimizing storage", "Strict adherence to Semantic Conventions"],
                "evidence_of_proficiency": "Distributed trace waterfall spanning multiple microservices and message queues.", "hours": 28.0
            },
            4: {
                "learning_outcomes": ["Deploy and scale high-availability OpenTelemetry Collector fleets on Kubernetes (OpenTelemetry Operator, DaemonSets vs Gateways).", "Transform and sanitize telemetry data using OTel Transformation Language (OTTL) to redact PII.", "Integrate multi-backend observability pipelines (Datadog, Grafana Tempo/Mimir, New Relic)."],
                "concepts_and_subskills": ["OpenTelemetry Operator for Kubernetes", "Agent / Gateway deployment patterns", "OpenTelemetry Transformation Language (OTTL)", "PII redaction and data masking in Collector processors", "Collector memory-ballast and queue-batch tuning"],
                "practical_exercises": [{"title": "Kubernetes OTel Operator with OTTL PII Redaction", "description": "Deploy the OTel Operator on Kubernetes, configure OTTL processors to strip sensitive authentication headers and credit card numbers from traces.", "task_type": "collector_governance"}],
                "expected_performance": "Operates high-availability Collector infrastructure on Kubernetes and enforces PII sanitization via OTTL.",
                "assessment_criteria": ["Zero PII data leaks in exported telemetry", "Resilient Collector fleet with zero packet drops under load spikes", "Optimal resource consumption"],
                "evidence_of_proficiency": "Kubernetes OpenTelemetry Operator deployment manifests and verified OTTL redaction tests.", "hours": 38.0
            },
            5: {
                "learning_outcomes": ["Architect enterprise-wide observability frameworks, vendor-agnostic telemetry standards, and SLO governance.", "Establish corporate observability policies eliminating proprietary vendor agent lock-in.", "Govern telemetry volume, cost attribution, and unified correlation across traces, metrics, and logs."],
                "concepts_and_subskills": ["Enterprise Observability Strategy & Architecture", "Vendor-agnostic telemetry standardization", "FinOps for Observability (controlling data ingestion costs)", "Correlated observability graphs and automated root-cause analysis"],
                "practical_exercises": [{"title": "Enterprise Observability Architecture & Cost Governance", "description": "Design an enterprise-wide OpenTelemetry platform eliminating vendor agent lock-in across 500 microservices, reducing observability spend by 50%.", "task_type": "architecture_blueprint"}],
                "expected_performance": "Principal Observability Architect directing enterprise telemetry standards, vendor independence, and reliability engineering.",
                "assessment_criteria": ["Complete vendor independence achieved via OpenTelemetry standard", "Massive reduction in telemetry ingestion costs via intelligent sampling", "Enterprise-wide SLO tracking and MTTR reduction"],
                "evidence_of_proficiency": "Enterprise Observability Architecture Strategy Blueprint and Telemetry Standards Manual.", "hours": 45.0
            }
        }
    }
}

