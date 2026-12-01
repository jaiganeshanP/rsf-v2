/**
 * Reusable keyword/abbreviation synonym dictionary and search matcher for frontend filtering.
 * Adding new abbreviations only requires extending KEYWORD_SYNONYMS.
 */
export const KEYWORD_SYNONYMS: Record<string, readonly string[]> = {
  jr: ["jr", "jr.", "junior", "associate"],
  "jr.": ["jr", "jr.", "junior", "associate"],
  junior: ["junior", "jr", "jr.", "associate"],
  associate: ["associate", "junior", "jr"],
  sr: ["sr", "sr.", "senior"],
  "sr.": ["sr", "sr.", "senior"],
  senior: ["senior", "sr", "sr."],
  lead: ["lead", "team lead", "technical lead", "tech lead", "tl"],
  tl: ["tl", "team lead", "tech lead", "technical lead"],
  "team lead": ["team lead", "tech lead", "technical lead", "tl", "lead"],
  "tech lead": ["tech lead", "team lead", "technical lead", "tl", "lead"],
  "technical lead": ["technical lead", "tech lead", "team lead", "tl", "lead"],
  mgr: ["mgr", "manager", "management"],
  manager: ["manager", "mgr", "management"],
  management: ["management", "manager", "mgr"],
  dev: ["dev", "developer", "development"],
  developer: ["developer", "dev", "development"],
  development: ["development", "developer", "dev"],
  eng: ["eng", "engineer", "engineering"],
  engineer: ["engineer", "eng", "engineering"],
  engineering: ["engineering", "engineer", "eng"],
  "c#": ["c#", "c-sharp", "csharp", ".net", "dotnet", ".net developer"],
  csharp: ["csharp", "c#", "c-sharp", ".net", "dotnet", ".net developer"],
  "c-sharp": ["c-sharp", "c#", "csharp", ".net", "dotnet", ".net developer"],
  ".net": [".net", "dotnet", "dot net", "dot-net", "c#", ".net developer"],
  dotnet: ["dotnet", ".net", "dot net", "dot-net", "c#", "dotnet developer", ".net developer"],
  "dot net": ["dot net", ".net", "dotnet", "dot-net", "c#", ".net developer"],
  "dot-net": ["dot-net", ".net", "dotnet", "dot net", "c#", ".net developer"],
  ".net developer": [".net developer", "dotnet developer", "dot net developer", "c# developer", ".net engineer"],
  "dotnet developer": ["dotnet developer", ".net developer", "dot net developer", "c# developer"],
  sdet: ["sdet", "software development engineer in test", "qa automation engineer", "test automation engineer", "qa engineer", "qa"],
  aml: ["aml", "anti-money laundering", "aml analyst", "compliance analyst", "kyc"],
  "anti-money laundering": ["anti-money laundering", "aml", "aml analyst", "kyc", "compliance"],
  kyc: ["kyc", "know your customer", "aml", "compliance"],
  qa: ["qa", "quality assurance", "sdet", "tester", "testing", "quality"],
  "quality assurance": ["quality assurance", "qa", "tester", "testing"],
  tester: ["tester", "qa", "quality assurance", "testing"],
  ba: ["ba", "business analyst"],
  "business analyst": ["business analyst", "ba"],
  pm: ["pm", "project manager", "product manager"],
  "project manager": ["project manager", "pm"],
  "product manager": ["product manager", "pm"],
  intern: ["intern", "internship", "trainee"],
  internship: ["internship", "intern", "trainee"],
  trainee: ["trainee", "intern", "internship"],
  fresher: ["fresher", "entry level", "entry-level", "graduate", "junior"],
  "entry level": ["entry level", "entry-level", "fresher", "graduate", "junior"],
  graduate: ["graduate", "fresher", "entry level", "junior"],
  "full stack": ["full stack", "full stack developer", "fullstack", "full-stack"],
  fullstack: ["fullstack", "full stack", "full stack developer", "full-stack"],
  "full-stack": ["full-stack", "full stack", "full stack developer", "fullstack"],
  be: ["be", "b.e.", "bachelor of engineering"],
  "bachelor of engineering": ["bachelor of engineering", "be", "b.e."],
  mca: ["mca", "master of computer applications"],
  "master of computer applications": ["master of computer applications", "mca"],
  k8s: ["k8s", "kubernetes"],
  kubernetes: ["kubernetes", "k8s"],
  js: ["js", "javascript"],
  javascript: ["javascript", "js"],
  ts: ["ts", "typescript"],
  typescript: ["typescript", "ts"],
  ml: ["ml", "machine learning"],
  "machine learning": ["machine learning", "ml"],
  bi: ["bi", "business intelligence"],
  "business intelligence": ["business intelligence", "bi"],
  sre: ["sre", "site reliability engineer", "site reliability"],
  "managing dir": ["managing dir", "managing director", "md"],
  md: ["md", "managing director", "managing dir"],
  cnc: ["cnc", "cnc machine operator", "g-code"],
  alaignment: ["alaignment", "alignment", "wheel alignment", "wheel alignment technician"],
  "wheel alaignment": ["wheel alaignment", "wheel alignment", "wheel alignment technician"],
  hvac: ["hvac", "hvac technician"],
  hr: ["hr", "human resources", "hr recruiter", "talent acquisition", "hr executive", "hr generalist"],
  "hr executive": ["hr executive", "hr generalist", "talent acquisition", "hr recruiter"],
  "hr generalist": ["hr generalist", "hr executive", "talent acquisition", "people operations"],
  py: ["py", "python", "python developer"],
  "py developer": ["py developer", "python developer", "python software engineer"],
  "python developer": ["python developer", "py developer", "python software engineer"],
  "java developer": ["java developer", "java engineer", "java software engineer"],
  "java engineer": ["java engineer", "java developer", "java software engineer"],
  "data analyst": ["data analyst", "business data analyst", "bi analyst"],
  "business data analyst": ["business data analyst", "data analyst", "bi analyst"],
  "ui/ux": ["ui/ux", "ui/ux designer", "product designer", "ux designer", "ui designer"],
  "ui/ux designer": ["ui/ux designer", "product designer", "ui/ux", "ux designer"],
  "product designer": ["product designer", "ui/ux designer", "ux designer"],
  seo: ["seo", "seo analyst", "seo executive", "seo specialist"],
  "seo analyst": ["seo analyst", "seo specialist", "seo executive"],
  "seo executive": ["seo executive", "seo specialist", "seo analyst"],
  "seo specialist": ["seo specialist", "seo analyst", "seo executive"],
  accountant: ["accountant", "financial accountant", "staff accountant", "cpa", "bookkeeper"],
  "financial accountant": ["financial accountant", "accountant", "staff accountant", "cpa"],
  cpa: ["cpa", "certified public accountant", "accountant", "financial accountant"],
  "mechanical engineer": ["mechanical engineer", "design engineer", "cad engineer", "mechanical design engineer"],
  "design engineer": ["design engineer", "mechanical engineer", "mechanical design engineer"],
  "cad engineer": ["cad engineer", "mechanical engineer", "mechanical design engineer"],
  "civil engineer": ["civil engineer", "structural engineer", "site civil engineer"],
  "structural engineer": ["structural engineer", "civil engineer", "staad.pro", "etabs"],
  rn: ["rn", "registered nurse", "staff nurse"],
  "registered nurse": ["registered nurse", "staff nurse", "rn", "clinical nurse"],
  cpc: ["cpc", "certified professional coder", "medical coder"],
  "medical coder": ["medical coder", "cpc", "clinical coder"],
  "digital marketing": ["digital marketing", "digital marketing executive", "growth marketer"],
  "digital marketing executive": ["digital marketing executive", "digital marketing", "growth marketer"],
};

const MULTI_WORD_KEYS = Object.keys(KEYWORD_SYNONYMS)
  .filter((k) => k.includes(" "))
  .sort((a, b) => b.length - a.length);

export function normalizeQuery(query: string): string {
  return query.trim().toLowerCase().replace(/\s+/g, " ");
}

const ROLE_TITLE_ABBREVIATIONS: Record<string, string> = {
  ai: "artificial intelligence",
  app: "application",
  dev: "developer",
  eng: "engineer",
  it: "information technology",
  jr: "junior",
  mgr: "manager",
  ml: "machine learning",
  qa: "quality assurance",
  seo: "search engine optimization",
  sr: "senior",
  sre: "site reliability engineer",
};

export function normalizeRoleTitle(title: string): string {
  return normalizeQuery(title)
    .replace(/\b(front|back)[ -]end\b/g, "$1end")
    .replace(/\bfull[- ]?stack\b/g, "full stack")
    .replace(/\s*[\/&]\s*|\band\b/g, " ")
    .replace(/\b[a-z]+\b\.?/g, (word) => {
      const expansion = ROLE_TITLE_ABBREVIATIONS[word.replace(/\.$/, "")];
      return typeof expansion === "string" ? expansion : word;
    })
    .replace(/\s+/g, " ")
    .trim();
}

function tokenizeWithPhrases(norm: string): string[] {
  const tokens: string[] = [];
  let remaining = norm;
  while (remaining.length > 0) {
    const matched = MULTI_WORD_KEYS.find(
      (phrase) => remaining === phrase || remaining.startsWith(`${phrase} `),
    );
    if (matched) {
      tokens.push(matched);
      remaining = remaining.slice(matched.length).trimStart();
    } else {
      const spaceIdx = remaining.indexOf(" ");
      if (spaceIdx === -1) {
        tokens.push(remaining);
        remaining = "";
      } else {
        tokens.push(remaining.slice(0, spaceIdx));
        remaining = remaining.slice(spaceIdx + 1).trimStart();
      }
    }
  }
  return tokens;
}

export function expandSearchTerms(query: string): string[][] {
  const norm = normalizeQuery(query);
  if (!norm) return [];

  if (KEYWORD_SYNONYMS[norm]) {
    return [Array.from(new Set([norm, ...KEYWORD_SYNONYMS[norm]]))];
  }

  return tokenizeWithPhrases(norm).map((token) => {
    const expanded = KEYWORD_SYNONYMS[token] ?? [token];
    return Array.from(new Set([token, ...expanded]));
  });
}

function termInText(term: string, haystack: string): boolean {
  if (term.length <= 3 && /^[a-z]+$/i.test(term)) {
    const escaped = term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return new RegExp(`\\b${escaped}\\b`, "i").test(haystack);
  }
  return haystack.includes(term);
}

export function matchesExpandedTerms(
  searchableTexts: Array<string | null | undefined>,
  termGroups: string[][],
): boolean {
  if (termGroups.length === 0) return true;
  const combined = searchableTexts
    .filter((t): t is string => Boolean(t))
    .join(" ")
    .toLowerCase();
  return termGroups.every((group) => group.some((term) => termInText(term, combined)));
}

