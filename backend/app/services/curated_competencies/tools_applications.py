"""Curated competency definitions for Tools & Applications (S003, S020, S025, S051)."""

from typing import Any

TOOLS_SKILLS: dict[str, dict[str, Any]] = {
    "S003": {
        "id": "S003",
        "name": "Microsoft Excel",
        "category": "Tools & Applications",
        "definition": "Use spreadsheets, formulas, pivot tables and analysis features.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Navigate worksheets, enter and format tabular financial and operational data.",
                    "Apply fundamental arithmetic and aggregation formulas (SUM, AVERAGE, COUNT, MIN, MAX).",
                    "Use cell referencing (relative and absolute $A$1 references) correctly.",
                ],
                "concepts_and_subskills": [
                    "Grid navigation & data types",
                    "Relative vs Absolute referencing ($)",
                    "Basic formulas (SUM, AVERAGE, COUNT, COUNTA)",
                    "Cell formatting (Currency, Percent, Date)",
                    "AutoFilter and sort ranges",
                ],
                "practical_exercises": [
                    {
                        "title": "Quarterly Budget Worksheet",
                        "description": "Construct an operating expenses table calculating department subtotals and percentage shares using absolute references.",
                        "task_type": "spreadsheet_task",
                    }
                ],
                "expected_performance": "Builds clean, error-free spreadsheets with standard formulas and formatting under guidance.",
                "assessment_criteria": [
                    "Zero #VALUE! or #REF! formula errors",
                    "Proper absolute referencing in copy-dragged formulas",
                    "Consistent currency and percentage formatting",
                ],
                "evidence_of_proficiency": "Formatted Excel workbook calculating department expense allocations.",
                "estimated_learning_hours": 10.0,
            },
            2: {
                "learning_outcomes": [
                    "Perform multi-criteria lookups using XLOOKUP, VLOOKUP, and INDEX/MATCH.",
                    "Summarize multidimensional datasets using PivotTables and PivotCharts with calculated fields.",
                    "Apply conditional formatting rules and nested logic (IF, AND, OR, SUMIFS, COUNTIFS).",
                ],
                "concepts_and_subskills": [
                    "XLOOKUP and INDEX/MATCH",
                    "PivotTables, slicers, and calculated fields",
                    "SUMIFS, COUNTIFS, AVERAGEIFS",
                    "Conditional formatting based on formula rules",
                    "Data validation dropdown lists",
                ],
                "practical_exercises": [
                    {
                        "title": "Sales Commission & Tier Analyzer",
                        "description": "Build a sales summary using XLOOKUP to match commission tiers, SUMIFS for rep totals, and a dynamic PivotTable with region slicers.",
                        "task_type": "analysis_workbook",
                    }
                ],
                "expected_performance": "Autonomously builds analytical spreadsheets, PivotTables, and multi-condition lookup models.",
                "assessment_criteria": [
                    "XLOOKUP exact match with robust fallback value",
                    "Accurate PivotTable summarization and grouping",
                    "Clear conditional formatting highlighting outliers",
                ],
                "evidence_of_proficiency": "Analytical Excel workbook with interactive slicers and verified calculation accuracy.",
                "estimated_learning_hours": 18.0,
            },
            3: {
                "learning_outcomes": [
                    "Construct dynamic array formulas using FILTER, UNIQUE, SORT, XMATCH, and LET.",
                    "Clean and automate tabular data ingestion pipelines using Power Query (Get & Transform).",
                    "Perform scenario sensitivity analysis using What-If Analysis, Data Tables, and Goal Seek.",
                ],
                "concepts_and_subskills": [
                    "Dynamic Array formulas (FILTER, UNIQUE, SORT, SEQUENCE)",
                    "LET function for formula optimization and readability",
                    "Power Query (M language) unpivoting, merging, and type transformation",
                    "Goal Seek and Scenario Manager",
                    "Two-variable Data Tables for sensitivity analysis",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated Monthly Pipeline ETL & Sensitivity Model",
                        "description": "Build a Power Query pipeline importing messy CSVs into an automated model with dynamic array filtering and a 2-way sensitivity table.",
                        "task_type": "power_query_model",
                    }
                ],
                "expected_performance": "Builds automated Power Query transformation models and dynamic array calculations without VBA.",
                "assessment_criteria": [
                    "Single-click Power Query refresh without manual reformatting",
                    "Efficient dynamic array spill range usage",
                    "Accurate sensitivity tables reflecting formula logic",
                ],
                "evidence_of_proficiency": "Power Query-driven financial model with automated data refresh and dynamic arrays.",
                "estimated_learning_hours": 28.0,
            },
            4: {
                "learning_outcomes": [
                    "Develop advanced analytical data models in Power Pivot using DAX measures and relationships.",
                    "Solve complex multi-variable optimization problems using Excel Solver (Simplex LP, GRG Nonlinear).",
                    "Implement enterprise workbook governance: worksheet protection, audit trails, and formula optimization.",
                ],
                "concepts_and_subskills": [
                    "Power Pivot Data Model & Star Schema relationships",
                    "DAX measures (CALCULATE, RELATED, FILTER, ALL)",
                    "Excel Solver optimization modeling and constraints",
                    "Formula auditing tools (Trace Precedents/Dependents)",
                    "Workbook encryption, sheet protection, and cell lock strategies",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Power Pivot Supply Chain Model",
                        "description": "Import 500,000 transaction rows into Power Pivot, construct relationship models with DAX time-intelligence measures, and solve logistics routing using Solver.",
                        "task_type": "advanced_data_model",
                    }
                ],
                "expected_performance": "Architects high-capacity Power Pivot models handling millions of rows with DAX measures and optimization solvers.",
                "assessment_criteria": [
                    "Star schema modeling with single-direction relationships",
                    "DAX measures utilizing CALCULATE correctly",
                    "Valid mathematical constraints in Solver solution",
                ],
                "evidence_of_proficiency": "Enterprise Power Pivot workbook with documented DAX measures and Solver optimization.",
                "estimated_learning_hours": 38.0,
            },
            5: {
                "learning_outcomes": [
                    "Establish corporate spreadsheet modeling standards (FAST standard), risk controls, and validation protocols.",
                    "Govern enterprise spreadsheet compliance under regulatory audits (SOX, BCBS 239).",
                    "Lead strategic modernization roadmaps transitioning high-risk Excel spreadsheets to cloud BI and databases.",
                ],
                "concepts_and_subskills": [
                    "FAST Standard for financial modeling",
                    "Regulatory model risk governance (SOX 404, BCBS 239)",
                    "Automated spreadsheet risk scanning and versioning",
                    "Modernization roadmaps (Excel to Power BI / SQL / Python)",
                ],
                "practical_exercises": [{"title": "Corporate Spreadsheet Governance Framework", "description": "Formulate enterprise spreadsheet modeling guidelines, risk tiering, and an automated migration plan for mission-critical models.", "task_type": "governance_policy"}],
                "expected_performance": "Principal enterprise spreadsheet authority establishing modeling governance, risk controls, and modernization frameworks.",
                "assessment_criteria": [
                    "Strict regulatory compliance and model validation conformity",
                    "Measurable reduction in corporate spreadsheet operational risk",
                    "Clear migration strategy for mission-critical workflows",
                ],
                "evidence_of_proficiency": "Enterprise Spreadsheet Risk Governance Policy and Modeling Standard Manual.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
    "S020": {
        "id": "S020",
        "name": "Git",
        "category": "Tools & Applications",
        "definition": "Manage source code using version control.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Initialize repositories, clone remote repositories, and check working directory status.",
                    "Stage, commit, and push code changes with descriptive commit messages.",
                    "Create, list, and switch local branches.",
                ],
                "concepts_and_subskills": [
                    "git init, git clone, git status",
                    "Staging area (git add) vs Working directory",
                    "git commit -m and Conventional Commits",
                    "git push, git pull",
                    "git branch, git switch / git checkout",
                ],
                "practical_exercises": [
                    {
                        "title": "Local Repository Setup & Feature Branching",
                        "description": "Initialize a local git repo, stage files, make atomic commits, create a feature branch, and push to a remote origin.",
                        "task_type": "git_workflow",
                    }
                ],
                "expected_performance": "Executes basic Git workflow operations and follows branch and commit message conventions.",
                "assessment_criteria": [
                    "Atomic, descriptive commit messages",
                    "Clean working directory status",
                    "Correct remote synchronization",
                ],
                "evidence_of_proficiency": "Git repository history showing atomic commits and structured feature branch.",
                "estimated_learning_hours": 10.0,
            },
            2: {
                "learning_outcomes": [
                    "Merge branches, resolve merge conflicts cleanly, and inspect diffs using git diff and git log.",
                    "Manage temporary uncommitted changes using git stash.",
                    "Open and participate in code reviews via Pull Requests (PRs / MRs).",
                ],
                "concepts_and_subskills": [
                    "git merge (Fast-forward vs 3-way merge)",
                    "Merge conflict resolution (markers <<<<<<, ======, >>>>>>)",
                    "git log --oneline --graph",
                    "git stash (save, pop, list, drop)",
                    "Pull Request / Merge Request etiquette",
                ],
                "practical_exercises": [
                    {
                        "title": "Merge Conflict Resolution Simulation",
                        "description": "Simulate conflicting edits on the same code line across two branches, merge them, resolve conflicts, and push verified code.",
                        "task_type": "conflict_resolution",
                    }
                ],
                "expected_performance": "Autonomously resolves merge conflicts, stashes work-in-progress, and contributes via Pull Requests.",
                "assessment_criteria": [
                    "Clean conflict resolution without deleting intended code",
                    "Clear merge commit documentation",
                    "Proficient git stash usage",
                ],
                "evidence_of_proficiency": "Resolved merge conflict commit and approved Pull Request thread.",
                "estimated_learning_hours": 18.0,
            },
            3: {
                "learning_outcomes": [
                    "Execute interactive rebasing (git rebase -i) to squash, edit, and reorder commit histories.",
                    "Cherry-pick specific commits across release branches.",
                    "Use git bisect to automatically locate commits introducing regression defects.",
                    "Configure SSH signing and .gitattributes for line ending consistency.",
                ],
                "concepts_and_subskills": [
                    "Interactive rebase (squash, fixup, drop, reword)",
                    "git cherry-pick and commit ranges",
                    "git bisect (start, bad, good, reset)",
                    "git reset (--soft, --mixed, --hard) vs git revert",
                    ".gitignore and .gitattributes (LF vs CRLF)",
                ],
                "practical_exercises": [
                    {
                        "title": "Interactive History Cleansing & Bug Bisect",
                        "description": "Clean a messy 10-commit feature branch into 2 logical atomic commits via interactive rebase, and use git bisect to pinpoint a introduced regression.",
                        "task_type": "advanced_git",
                    }
                ],
                "expected_performance": "Maintains linear git histories via rebasing, diagnoses bugs with bisect, and executes safe reverts.",
                "assessment_criteria": [
                    "Clean linear commit history without merge bubbles",
                    "Automated regression discovery via git bisect",
                    "Safe handling of git reset without unrecoverable code loss",
                ],
                "evidence_of_proficiency": "Refactored Git branch history and git bisect execution log.",
                "estimated_learning_hours": 28.0,
            },
            4: {
                "learning_outcomes": [
                    "Recover lost commits using git reflog and commit dangling blob inspection.",
                    "Manage multi-repository codebases using Git Submodules and Git Worktrees.",
                    "Implement pre-commit hooks and branch protection policies (Husky, lint-staged).",
                ],
                "concepts_and_subskills": [
                    "git reflog and commit SHA recovery",
                    "Git Worktrees (multiple checked-out branches simultaneously)",
                    "Git Submodules and Subtrees",
                    "Client-side Git Hooks (pre-commit, commit-msg)",
                    "Repository bloat management and git filter-repo / BFG Repo-Cleaner",
                ],
                "practical_exercises": [
                    {
                        "title": "Reflog Disaster Recovery & Multi-Worktree Setup",
                        "description": "Simulate an accidental git reset --hard, recover orphaned commits via git reflog, and configure Git Worktrees for concurrent hotfix development.",
                        "task_type": "recovery_and_tooling",
                    }
                ],
                "expected_performance": "Recovers corrupted repositories, configures multi-worktrees, and optimizes repository storage.",
                "assessment_criteria": [
                    "Successful restoration of deleted commits using reflog",
                    "Effective multi-worktree parallel workflow",
                    "Elimination of large binary files from git history",
                ],
                "evidence_of_proficiency": "Documented repository recovery walkthrough and active multi-worktree workspace.",
                "estimated_learning_hours": 38.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise source code management topologies, monorepo vs polyrepo strategies, and trunk-based development.",
                    "Establish organization-wide branch protection rules, mandatory code reviews, and cryptographic commit verification.",
                    "Govern disaster recovery, high-availability Git hosting (GitHub Enterprise / GitLab), and compliance auditing.",
                ],
                "concepts_and_subskills": [
                    "Trunk-Based Development vs GitFlow at scale",
                    "Monorepo scaling (Sparse checkout, virtual file systems, Scalar)",
                    "Cryptographic commit verification (GPG / SSH signing enforcement)",
                    "Enterprise audit compliance and access control policies",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Git Governance & Trunk-Based Blueprint",
                        "description": "Design organization-wide source control policy enforcing trunk-based development, automated branch protection, signed commits, and SOC2 compliance auditing.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal SCM architect setting enterprise version control policies, monorepo architectures, and security governance.",
                "assessment_criteria": [
                    "Scalable branching strategy supporting hundreds of concurrent engineers",
                    "100% cryptographic verification and compliance sign-off",
                    "Automated quality gates preventing regressions",
                ],
                "evidence_of_proficiency": "Enterprise Source Code Governance Policy and SCM Architecture Blueprint.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
    "S025": {
        "id": "S025",
        "name": "Linux Administration",
        "category": "Tools & Applications",
        "definition": "Administer Linux systems, users, services and processes.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Navigate the Linux filesystem and manipulate files (ls, cd, cp, mv, rm, mkdir).",
                    "View and inspect text files and system logs (cat, less, head, tail, grep).",
                    "Manage file permissions and ownership (chmod, chown, chgrp).",
                ],
                "concepts_and_subskills": [
                    "Linux FHS (Filesystem Hierarchy Standard)",
                    "Basic shell commands & piping (|)",
                    "File permissions (rwx, octal notation 755/644)",
                    "User vs group ownership",
                    "Standard I/O redirection (>, >>, 2>&1)",
                ],
                "practical_exercises": [
                    {
                        "title": "Log Triage & Permission Hardening",
                        "description": "Inspect /var/log/syslog, filter errors using grep, and configure strict permissions on sensitive application files.",
                        "task_type": "cli_exercise",
                    }
                ],
                "expected_performance": "Navigates Linux terminals, manipulates files, inspects logs, and sets permissions safely.",
                "assessment_criteria": [
                    "Correct octal and symbolic chmod usage",
                    "Effective grep filtering of syslog output",
                    "Safe file removal without accidental root deletions",
                ],
                "evidence_of_proficiency": "Terminal session transcript demonstrating log filtering and permission management.",
                "estimated_learning_hours": 12.0,
            },
            2: {
                "learning_outcomes": [
                    "Manage background processes and monitor system resources (ps, top, htop, kill, pkill).",
                    "Control system services and daemon lifecycles using systemctl and journalctl.",
                    "Manage software packages and repositories using apt/dnf/yum.",
                ],
                "concepts_and_subskills": [
                    "Process lifecycles, PID, signals (SIGTERM, SIGKILL)",
                    "systemd unit management (systemctl start, stop, enable, status)",
                    "systemd journal logs (journalctl -u, -f)",
                    "Package management (apt update/install, dnf)",
                    "Disk space inspection (df -h, du -sh)",
                ],
                "practical_exercises": [
                    {
                        "title": "Custom Systemd Service Deployment",
                        "description": "Create a custom systemd unit file for a Python daemon, configure auto-restart on failure, and verify service logs via journalctl.",
                        "task_type": "service_setup",
                    }
                ],
                "expected_performance": "Autonomously configures systemd units, monitors system load, and manages package updates.",
                "assessment_criteria": [
                    "Well-formed systemd unit with proper Restart and User directives",
                    "Accurate process resource analysis",
                    "Proper package installation without broken dependencies",
                ],
                "evidence_of_proficiency": "Operational systemd service unit file with verified service status and restart logs.",
                "estimated_learning_hours": 20.0,
            },
            3: {
                "learning_outcomes": [
                    "Author robust Bash automation scripts with error trapping (set -euo pipefail) and argument parsing.",
                    "Configure SSH server hardening, key-based authentication, and sudoers privileges.",
                    "Manage storage volumes, filesystems, and mount points (fdisk, mkfs, mount, /etc/fstab, LVM basics).",
                ],
                "concepts_and_subskills": [
                    "Bash scripting (variables, functions, trap, set -euo pipefail)",
                    "SSH hardening (sshd_config, ssh-keygen, authorized_keys, disable root login)",
                    "sudoers configuration (/etc/sudoers.d, visudo)",
                    "LVM (Physical Volumes, Volume Groups, Logical Volumes)",
                    "/etc/fstab persistence and mount options",
                ],
                "practical_exercises": [
                    {
                        "title": "Automated Backup & SSH Hardening Script",
                        "description": "Write an idempotent Bash script that hardens sshd_config, provisions an unprivileged deploy user with sudo rights, and sets up automated backup rsync.",
                        "task_type": "bash_automation",
                    }
                ],
                "expected_performance": "Writes production-ready Bash automation scripts, configures LVM storage, and hardens SSH access.",
                "assessment_criteria": [
                    "Idempotent script execution with strict error handling",
                    "Verified SSH hardening blocking password and root logins",
                    "Persistent fstab mounts verified across reboot",
                ],
                "evidence_of_proficiency": "Hardened Linux server configuration verified with automated audit script.",
                "estimated_learning_hours": 30.0,
            },
            4: {
                "learning_outcomes": [
                    "Diagnose network and socket bottlenecks using ss, netstat, ip, iptables/nftables, and tcpdump.",
                    "Tune Linux kernel sysctl parameters for high-throughput networking and virtual memory (vm.swappiness, somaxconn).",
                    "Configure security boundaries using AppArmor / SELinux policies and auditd auditing.",
                ],
                "concepts_and_subskills": [
                    "Linux networking stack (ip route, ss, nftables, tcpdump)",
                    "Kernel tuning (/etc/sysctl.conf, TCP buffers, ephemeral ports)",
                    "SELinux / AppArmor profiles, contexts, and troubleshooting",
                    "Auditd logging and security incident analysis",
                    "cgroups and Linux namespaces internals",
                ],
                "practical_exercises": [
                    {
                        "title": "High-Concurrency Kernel Tuning & Packet Analysis",
                        "description": "Triage network packet drops on a loaded web server, tune TCP backlog buffers and file descriptor limits in sysctl, and capture HTTP traffic via tcpdump.",
                        "task_type": "kernel_tuning",
                    }
                ],
                "expected_performance": "Tunes Linux kernel parameters for mission-critical performance, configures firewalls, and troubleshoots packet loss.",
                "assessment_criteria": [
                    "Demonstrated reduction in network socket drops under benchmark load",
                    "Hardened firewall rules using nftables",
                    "SELinux enforcing mode without broken application permissions",
                ],
                "evidence_of_proficiency": "Linux performance benchmark and network packet analysis report.",
                "estimated_learning_hours": 40.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise Linux infrastructure, golden image pipelines, and immutable OS deployment at scale.",
                    "Establish enterprise Linux security compliance (CIS Benchmarks, DISA STIGs, SOC2).",
                    "Direct kernel patch lifecycle governance, zero-downtime live kernel patching (kpatch/kexec), and disaster recovery.",
                ],
                "concepts_and_subskills": [
                    "CIS Linux Benchmark hardening automation",
                    "Live kernel patching (kpatch / livepatch)",
                    "Immutable Linux architectures (Flatcar, Fedora CoreOS)",
                    "Enterprise fleet automation and inventory telemetry",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise CIS Benchmark Hardened Image Pipeline",
                        "description": "Build an automated Packer pipeline creating CIS Benchmark Level 2 compliant Linux images with automated compliance validation.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal infrastructure architect setting enterprise Linux standards, CIS benchmark compliance, and fleet automation.",
                "assessment_criteria": [
                    "100% compliance with CIS Level 2 hardening benchmarks",
                    "Zero downtime kernel patch application across cluster",
                    "Automated fleet security scanning and remediation",
                ],
                "evidence_of_proficiency": "Enterprise Linux Operating System Architecture and CIS Compliance Standard.",
                "estimated_learning_hours": 50.0,
            },
        },
    },
    "S051": {
        "id": "S051",
        "name": "Puppet Configuration Management",
        "category": "Tools & Applications",
        "definition": "Manage server configuration using Puppet manifests.",
        "levels": {
            1: {
                "learning_outcomes": [
                    "Understand declarative configuration management and the Puppet resource abstraction layer (RAL).",
                    "Inspect and apply simple Puppet manifests locally using puppet apply.",
                    "Declare basic resources (file, package, service, user) in Puppet code (.pp).",
                ],
                "concepts_and_subskills": [
                    "Declarative vs Imperative configuration",
                    "Puppet Resource Types (package, file, service, user)",
                    "puppet apply and puppet resource commands",
                    "Manifest syntax and resource declarations",
                ],
                "practical_exercises": [
                    {
                        "title": "Web Server Local Manifest",
                        "description": "Write a standalone Puppet manifest that installs nginx, ensures service running, and drops an index.html file.",
                        "task_type": "puppet_manifest",
                    }
                ],
                "expected_performance": "Writes and applies valid single-manifest Puppet resources locally without syntax errors.",
                "assessment_criteria": [
                    "Valid Puppet DSL syntax",
                    "Idempotent resource declaration",
                    "Successful application using puppet apply",
                ],
                "evidence_of_proficiency": "Tested Puppet manifest file with verified local state convergence.",
                "estimated_learning_hours": 10.0,
            },
            2: {
                "learning_outcomes": [
                    "Organize Puppet code into reusable modules with standard directory structure.",
                    "Manage resource dependencies using ordering arrows (->, ~>) and require/notify metaparameters.",
                    "Use Puppet facts (Facter) for dynamic configuration decisions.",
                ],
                "concepts_and_subskills": [
                    "Puppet Modules directory structure (manifests, files, templates)",
                    "Resource ordering (require, notify, subscribe, before)",
                    "Facter facts (os, networking, memory)",
                    "Defined resource types vs classes",
                ],
                "practical_exercises": [
                    {
                        "title": "Modular Nginx Configuration Module",
                        "description": "Create an nginx module with class parameters, service notifications upon configuration changes, and Facter-driven port bindings.",
                        "task_type": "puppet_module",
                    }
                ],
                "expected_performance": "Builds structured Puppet modules with accurate dependency ordering and service refresh triggers.",
                "assessment_criteria": [
                    "Correct resource notification triggering service restart on config change",
                    "Clean module directory layout conforming to Puppet Forge standards",
                    "Dynamic fact utilization",
                ],
                "evidence_of_proficiency": "Complete Puppet module directory with tests and documentation.",
                "estimated_learning_hours": 18.0,
            },
            3: {
                "learning_outcomes": [
                    "Decouple code from data using Hiera hierarchical data lookups (YAML backend).",
                    "Author dynamic configuration templates using EPP (Embedded Puppet) and ERB.",
                    "Set up Puppet Agent / Server architecture and node classification.",
                ],
                "concepts_and_subskills": [
                    "Hiera hierarchy (common, environment, role, node)",
                    "EPP templates (Embedded Puppet syntax)",
                    "Puppet Server / Agent SSL certificate signing",
                    "Environment-based deployment (production, staging)",
                    "Control repositories & r10k / Code Manager",
                ],
                "practical_exercises": [
                    {
                        "title": "Hiera-Driven Multi-Tier Database Configuration",
                        "description": "Configure PostgreSQL across dev/prod environments using Hiera data overrides and dynamic EPP postgresql.conf templates.",
                        "task_type": "hiera_automation",
                    }
                ],
                "expected_performance": "Architects Hiera data hierarchies, parameterized classes, and dynamic templates in Puppet Server fleets.",
                "assessment_criteria": [
                    "Strict separation of configuration data from code",
                    "Correct Hiera lookup resolution across environment hierarchies",
                    "Clean EPP template compilation without syntax errors",
                ],
                "evidence_of_proficiency": "Puppet Control Repository with Hiera hierarchy and sample environment configurations.",
                "estimated_learning_hours": 28.0,
            },
            4: {
                "learning_outcomes": [
                    "Write automated module unit tests using rspec-puppet and beaker/litmus integration tests.",
                    "Develop custom Ruby facts and custom Puppet resource types/providers.",
                    "Optimize Puppet catalog compilation performance on high-density Puppet Servers.",
                ],
                "concepts_and_subskills": [
                    "rspec-puppet unit testing",
                    "Custom facts in Ruby (Facter.add)",
                    "Custom resource types and providers in Ruby",
                    "Puppet Server memory and JRuby worker tuning",
                    "PuppetDB queries and exported resources (@@)",
                ],
                "practical_exercises": [
                    {
                        "title": "Custom Provider & RSpec Test Suite",
                        "description": "Develop a custom Puppet provider in Ruby for managing a proprietary application license, complete with rspec-puppet unit tests.",
                        "task_type": "custom_provider",
                    }
                ],
                "expected_performance": "Authors custom Ruby resource providers, unit tests modules with rspec-puppet, and tunes catalog compilation.",
                "assessment_criteria": [
                    "100% passing rspec-puppet test coverage",
                    "Robust Ruby error handling in custom provider",
                    "Sub-second catalog compile time optimization",
                ],
                "evidence_of_proficiency": "Puppet module repository with custom Ruby provider and passing rspec test suite.",
                "estimated_learning_hours": 38.0,
            },
            5: {
                "learning_outcomes": [
                    "Architect enterprise-scale configuration management across hybrid cloud and on-premises fleets.",
                    "Establish automated compliance enforcement, configuration drift detection, and SOC2 audit reporting.",
                    "Formulate strategic roadmaps evaluating Puppet modernization alongside Ansible, Terraform, and GitOps.",
                ],
                "concepts_and_subskills": [
                    "Enterprise Puppet Server HA and disaster recovery",
                    "Configuration drift enforcement and continuous remediation",
                    "Compliance as Code and regulatory security benchmarking",
                    "Modernization strategy: Puppet to GitOps / Cloud-Init / Ansible",
                ],
                "practical_exercises": [
                    {
                        "title": "Enterprise Fleet Configuration Governance & Evolution",
                        "description": "Architect enterprise Puppet infrastructure managing 10,000 nodes with continuous drift enforcement and an automated modernization pathway.",
                        "task_type": "architecture_blueprint",
                    }
                ],
                "expected_performance": "Principal enterprise infrastructure architect governing configuration drift, compliance, and configuration evolution.",
                "assessment_criteria": [
                    "Scalable architecture supporting 10,000+ nodes",
                    "Continuous automated drift detection and correction",
                    "Clear strategy for coexistence with modern cloud-native toolchains",
                ],
                "evidence_of_proficiency": "Enterprise Configuration Management Blueprint and Fleet Governance Standard.",
                "estimated_learning_hours": 45.0,
            },
        },
    },
}

