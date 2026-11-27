/**
 * Skill Classification & Tools/Practice Decomposition for RoleSkillMap.
 *
 * Distinguishes skills into:
 * - "Practice": Operational processes, administrative workflows, methodologies, and engineering practices.
 * - "Tool": Software utilities, runtime platforms, programming languages, databases, and CLI tools.
 * - "Foundational": Common foundational competencies (communication, aptitude, workplace skills).
 */

export type SkillNature = "Practice" | "Tool" | "Foundational";

export interface SkillToolAndPractice {
  nature: SkillNature;
  primaryLabel: string;
  tools: string[];
  practice: string;
}

const KNOWN_SKILL_MAP: Record<
  string,
  { nature: SkillNature; tools: string[]; practice: string }
> = {
  "storage & lvm management": {
    nature: "Practice",
    tools: ["LVM (pvcreate, vgextend, lvcreate)", "fdisk / parted", "mkfs", "/etc/fstab", "lsblk"],
    practice: "Partitioning, logical volume expansion, filesystem mounting, and storage persistence",
  },
  "cron & task automation": {
    nature: "Practice",
    tools: ["crontab", "systemd-timers", "anacron", "at", "bash"],
    practice: "Scheduled job execution, periodic maintenance automation, and execution logging",
  },
  "user & permission management": {
    nature: "Practice",
    tools: ["useradd / usermod", "sudoers", "chown / chmod", "POSIX ACLs", "PAM"],
    practice: "Role-based user provisioning, least-privilege access, and directory permissions",
  },
  "system monitoring": {
    nature: "Practice",
    tools: ["top / htop", "vmstat", "iostat", "sar", "journald", "Prometheus / Grafana"],
    practice: "Host telemetry, resource bottleneck isolation (CPU/RAM/IO), and alert response",
  },
  "firewall & selinux hardening": {
    nature: "Practice",
    tools: ["nftables", "iptables", "ufw", "firewalld", "semanage", "audit2allow"],
    practice: "Network perimeter filtering, mandatory access control (MAC), and host defense",
  },
  "ssh & key management": {
    nature: "Practice",
    tools: ["ssh-keygen", "sshd_config", "authorized_keys", "fail2ban", "bastion host"],
    practice: "Zero-trust remote access, public key authentication, and key lifecycle rotation",
  },
  "tcp/ip networking": {
    nature: "Practice",
    tools: ["iproute2 (ip addr, ip route)", "netstat / ss", "tcpdump", "dig / nslookup", "curl"],
    practice: "Network route diagnostics, packet inspection, DNS resolution, and interface bonding",
  },
  "systemd & service management": {
    nature: "Practice",
    tools: ["systemctl", "journalctl", "systemd unit files (/etc/systemd/system/)"],
    practice: "Daemon lifecycle management, automated recovery policies, and structured logging",
  },
  "linux administration": {
    nature: "Practice",
    tools: ["RHEL / Ubuntu / Debian", "systemctl", "coreutils", "bash"],
    practice: "Enterprise server configuration, OS kernel tuning, and production troubleshooting",
  },
  "nginx / apache administration": {
    nature: "Tool",
    tools: ["nginx.conf", "httpd.conf", "certbot (Let's Encrypt)", "openssl"],
    practice: "Reverse proxying, load balancing, virtual hosts, and TLS termination",
  },
  "package management (apt/yum)": {
    nature: "Tool",
    tools: ["apt / apt-get", "yum / dnf", "rpm", "dpkg"],
    practice: "Repository mirroring, package pinning, dependency resolution, and safe patching",
  },
  "docker": {
    nature: "Tool",
    tools: ["Docker CLI", "Dockerfile", "Docker Compose", "containerd"],
    practice: "Container packaging, immutable image builds, and host runtime storage isolation",
  },
  "ansible": {
    nature: "Tool",
    tools: ["ansible-playbook", "YAML roles", "Inventory", "Ansible Galaxy"],
    practice: "Infrastructure as Code (IaC), declarative fleet configuration, and idempotency",
  },
  "bash scripting": {
    nature: "Tool",
    tools: ["bash", "sh", "coreutils (sed, awk, grep, xargs)"],
    practice: "Automated administrative workflows, robust error handling, and batch jobs",
  },
  "git": {
    nature: "Tool",
    tools: ["git CLI", "GitHub / GitLab / Bitbucket", "SSH keys"],
    practice: "Trunk-based development, pull request code review, and release branching",
  },
  "rest api design": {
    nature: "Practice",
    tools: ["OpenAPI / Swagger", "Postman", "curl"],
    practice: "Resource modeling, HTTP verb/status semantics, and contract versioning",
  },
  "automated testing": {
    nature: "Practice",
    tools: ["JUnit 5", "Mockito", "pytest", "Jest", "Cypress"],
    practice: "Test-driven validation, automated regression suites, and CI coverage verification",
  },
  "software debugging": {
    nature: "Practice",
    tools: ["gdb", "jstack / jmap", "strace", "ltrace", "APM profilers"],
    practice: "Stack trace diagnosis, race condition isolation, and memory leak profiling",
  },
  "microservices architecture": {
    nature: "Practice",
    tools: ["API Gateway", "Kafka / RabbitMQ", "Docker", "Service Mesh"],
    practice: "Domain-driven boundary decomposition, distributed resilience, and async messaging",
  },
  "sql": {
    nature: "Tool",
    tools: ["PostgreSQL", "MySQL", "Oracle SQL", "EXPLAIN ANALYZE"],
    practice: "Relational querying, index optimization, and ACID transactional integrity",
  },
  "oop": {
    nature: "Practice",
    tools: ["UML diagrams", "Static analysis (SonarQube)", "Design patterns"],
    practice: "Object-oriented modularity, SOLID principles, and clean domain abstractions",
  },
};

const TOOL_KEYWORDS = [
  "docker", "kubernetes", "ansible", "terraform", "git", "jenkins", "gitlab", "github",
  "bash", "shell", "python", "java", "sql", "mysql", "postgresql", "oracle", "mongodb",
  "redis", "nginx", "apache", "prometheus", "grafana", "wireshark", "postman", "jira",
  "confluence", "linux", "ubuntu", "rhel", "debian", "centos", "maven", "gradle",
  "spring", "react", "node", "npm", "yarn", "helm", "kafka", "rabbitmq", "aws", "azure", "gcp"
];

const PRACTICE_KEYWORDS = [
  "management", "automation", "administration", "design", "testing", "troubleshooting",
  "analysis", "engineering", "architecture", "optimization", "hardening", "monitoring",
  "review", "workflow", "lifecycle", "maintenance", "provisioning", "governance", "security"
];

/**
 * Classifies a skill and extracts its practical application vs toolset.
 */
export function classifySkillNature(
  skillName: string,
  category: string = "",
  definition: string = "",
  skillType: string = "Role-Specific"
): SkillToolAndPractice {
  const normName = skillName.trim().toLowerCase();
  const normCat = category.trim().toLowerCase();
  const normDef = definition.trim().toLowerCase();

  // 1. Common Foundational Skills
  if (skillType === "Common Foundational") {
    return {
      nature: "Foundational",
      primaryLabel: "Foundational",
      tools: ["Collaboration Suites", "Email / Documentation", "Presentation Software"],
      practice: definition || "Core foundational professional execution, communication, and problem-solving",
    };
  }

  // 2. Known Pre-Mapped Skills
  if (KNOWN_SKILL_MAP[normName]) {
    const mapped = KNOWN_SKILL_MAP[normName];
    return {
      nature: mapped.nature,
      primaryLabel: mapped.nature,
      tools: mapped.tools,
      practice: definition || mapped.practice,
    };
  }

  // 3. Category & Keyword Heuristics
  const isExplicitToolCat = normCat.includes("tool") || normCat.includes("framework") || normCat.includes("language") || normCat.includes("library") || normCat.includes("database");
  const hasToolKeyword = TOOL_KEYWORDS.some((kw) => normName.includes(kw));
  const hasPracticeKeyword = PRACTICE_KEYWORDS.some((kw) => normName.includes(kw));

  if (hasPracticeKeyword && !isExplicitToolCat) {
    // Extract potential tools mentioned in definition or name
    const foundTools: string[] = [];
    for (const kw of TOOL_KEYWORDS) {
      if (normDef.includes(kw) || normName.includes(kw)) {
        foundTools.push(kw.toUpperCase());
      }
    }
    return {
      nature: "Practice",
      primaryLabel: "Practice",
      tools: foundTools.length > 0 ? foundTools : ["Relevant CLI / Utilities"],
      practice: definition || `${skillName} operational methodology and execution`,
    };
  }

  if (isExplicitToolCat || hasToolKeyword) {
    return {
      nature: "Tool",
      primaryLabel: "Tool",
      tools: [skillName],
      practice: definition || `Application of ${skillName} in production workflows`,
    };
  }

  // Default to Practice for Role-Specific technical capabilities
  return {
    nature: "Practice",
    primaryLabel: "Practice",
    tools: ["Domain-specific tooling"],
    practice: definition || `${skillName} practical execution`,
  };
}
