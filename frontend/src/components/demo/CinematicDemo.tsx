"use client";

import { useRef, useState, type CSSProperties } from "react";
import Link from "next/link";
import { motion, useReducedMotion } from "framer-motion";
import { useTheme } from "@/lib/theme-context";
import { CinematicAtmosphere } from "@/components/CinematicAtmosphere";
import { gap, ladder, roadmap, roles, type Role, type Skill } from "@/data/sample";

const levels = [1, 2, 3, 4, 5];
const categories = ["Technical", "Behavioural", "Leadership", "Domain", "Tools", "Communication"];
const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const point = (i: number, level: number) => {
  const angle = i * Math.PI / 3 - Math.PI / 2;
  return [50 + Math.cos(angle) * level * 6.5, 50 + Math.sin(angle) * level * 6.5];
};
const polygon = (values: number[]) => values.map((level, i) => point(i, level).join(",")).join(" ");
const shortfall = (skill: Skill) => gap(skill) + (gap(skill) === 1 ? " level" : " levels");

interface Selection {
  role: Role;
  skill: Skill;
  chooseRole: (role: Role) => void;
  chooseSkill: (skill: Skill) => void;
}

function Brand() {
  return <Link href="/" className="demo-brand">
    <svg viewBox="0 0 36 36" width="34" fill="none" aria-hidden="true">
      <path d="M18 2 32 10v16l-14 8-14-8V10z" stroke="var(--amber)" strokeWidth="1.5" />
      <path d="M18 9 26 13.5v9L18 27l-8-4.5v-9z" stroke="var(--teal)" strokeWidth="1.5" />
    </svg>
    <strong>RSF</strong><span>Role Skill Framework</span>
  </Link>;
}

function RolePicker({ role, chooseRole }: Pick<Selection, "role" | "chooseRole">) {
  return <div className="demo-pills" role="group" aria-label="Sample roles">
    {roles.map(item => <button key={item.name} aria-pressed={item === role} onClick={() => chooseRole(item)}>{item.name}</button>)}
  </div>;
}

function HeroRadar(selection: Selection) {
  const { role, skill, chooseSkill } = selection;
  const reduced = useReducedMotion();
  const transition = { duration: reduced ? 0 : .9, ease: [.2, .8, .2, 1] as const };
  return <section className="demo-hero">
    <CinematicAtmosphere />
    <div className="demo-wrap demo-hero-grid">
      <div className="demo-intro">
        <p className="demo-mono demo-badge"><i /> RSF · Role Skill Framework</p>
        <h1>See what every role demands, and where your people <em>stand.</em></h1>
        <p>Turn role definitions into live skill maps, see where employees meet the bar, and build a learning plan around the gaps.</p>
        <div className="demo-actions"><a className="demo-primary" href="#explorer">Explore a role</a><a className="demo-button" href="#gap">See the gap view</a></div>
        <ul className="demo-proof demo-mono"><li>5 proficiency levels</li><li>Mandatory + preferred</li><li>Official vs AI, always labelled</li></ul>
      </div>
      <div className="demo-radar-shell"><div className="demo-flare" aria-hidden="true" />
        <div className="demo-panel demo-radar-card">
          <div className="demo-between"><span className="demo-mono">Live skill map</span><strong>{role.name}</strong></div>
          <div className="demo-chart">
            <div className="demo-sweep" aria-hidden="true"><i /></div>
            <svg className="demo-radar" viewBox="0 0 100 100" aria-hidden="true">
              {levels.map(level => <polygon key={level} points={polygon(role.skills.map(() => level))} />)}
              {role.skills.map((_, index) => {
                const [x, y] = point(index, 5);
                return <line key={index} x1="50" y1="50" x2={x} y2={y} />;
              })}
              {(["required", "current"] as const).map(key => <g key={key} className={"demo-" + key}>
                <motion.polygon initial={false} animate={{ points: polygon(role.skills.map(item => item[key])) }} transition={transition} />
                {role.skills.map((item, index) => {
                  const [cx, cy] = point(index, item[key]);
                  return <motion.circle key={index} initial={false} animate={{ cx, cy }} transition={transition} r={key === "required" ? 1.2 : .95} />;
                })}
              </g>)}
            </svg>
            {role.skills.map((item, index) => <button key={index} className={"demo-axis axis-" + index} aria-pressed={skill === item} onClick={() => chooseSkill(item)} aria-label={item.name + ", level " + item.current + " current, level " + item.required + " required"}>
              <strong>{item.short}</strong><small><span className="demo-current">L{item.current}</span> / <span className="demo-required">L{item.required}</span></small>
            </button>)}
          </div>
          <div className="demo-legend"><span className="demo-required">Required level</span><span className="demo-current">Employee level</span></div>
          <RolePicker {...selection} />
        </div>
      </div>
    </div>
  </section>;
}
function RoleExplorer(selection: Selection) {
  const { role, skill, chooseSkill } = selection;
  return <section className="demo-wrap demo-section" id="explorer">
    <h2>Role Explorer</h2><RolePicker {...selection} />
    <div className="demo-columns">
      <div className="demo-panel demo-list" role="group" aria-label="Skills">
        {role.skills.map(item => <button key={item.name} aria-pressed={item === skill} onClick={() => chooseSkill(item)}>
          <span><strong>{item.name}</strong><small className="demo-mono">{item.category}</small></span>
          <small className="demo-type">{item.mandatory ? "Mandatory" : "Preferred"}</small>
          <span className="demo-skill-level"><span className="demo-levels" aria-hidden="true">{levels.map(level => <i key={level} data-current={level <= item.current} data-gap={level > item.current && level <= item.required} data-required={level === item.required} />)}</span><small>L{item.current} now · L{item.required} required</small></span>
        </button>)}
      </div>
      <div className="demo-panel demo-detail" aria-live="polite">
        <small className="demo-mono">{skill.category} · {skill.mandatory ? "Mandatory" : "Preferred"}</small>
        <h3>{skill.name}</h3>
        <strong className={gap(skill) ? "demo-gap" : "demo-current"}>{gap(skill) ? shortfall(skill) + " to close" : "Meets the requirement"}</strong>
        <div className="demo-source demo-current"><b>Official · from the framework</b><p>{skill.official}</p></div>
        <div className="demo-source demo-ai"><b>AI suggestion · not part of the framework</b><p>{skill.tip}</p></div>
        <h4>Proficiency ladder</h4>
        <ol className="demo-ladder">{ladder.map(({ title, meaning }, index) => <li key={title}>
          <span><strong>L{index + 1} {title}</strong><small>{meaning}</small></span>
          <span>{skill.required === index + 1 && <small className="demo-required">Required</small>}{skill.current === index + 1 && <small className="demo-current">Current</small>}</span>
        </li>)}</ol>
      </div>
    </div>
  </section>;
}

function GapView({ role, only, setOnly }: { role: Role; only: boolean; setOnly: (value: boolean) => void }) {
  const reduced = useReducedMotion();
  const gaps = role.skills.filter(gap);
  const mandatory = gaps.filter(skill => skill.mandatory).length;
  const covered = role.skills.reduce((sum, skill) => sum + Math.min(skill.current, skill.required), 0);
  const needed = role.skills.reduce((sum, skill) => sum + skill.required, 0);
  const readiness = Math.round(100 * covered / needed);
  return <section className="demo-wrap demo-section" id="gap">
    <h2>Gap view</h2>
    <div className="demo-columns demo-gap-columns">
      <div className="demo-panel demo-detail">
        <div className="demo-ring" aria-live="polite"><svg viewBox="0 0 120 120" aria-hidden="true">
          <circle cx="60" cy="60" r="53" /><motion.circle cx="60" cy="60" r="53" pathLength={100} strokeDasharray="100" initial={false} animate={{ strokeDashoffset: 100 - readiness }} transition={{ duration: reduced ? 0 : 1.2 }} />
        </svg><div><strong>{readiness}%</strong><span>Role readiness</span></div></div>
        <dl className="demo-ladder"><div><dt>Mandatory gaps</dt><dd>{mandatory}</dd></div><div><dt>Preferred gaps</dt><dd>{gaps.length - mandatory}</dd></div><div><dt>Skills meeting the requirement</dt><dd>{role.skills.length - gaps.length}</dd></div></dl>
      </div>
      <div className="demo-panel demo-detail">
        <div className="demo-between"><strong>{role.name}</strong><div className="demo-pills" role="group" aria-label="Filter gap view">
          <button aria-pressed={!only} onClick={() => setOnly(false)}>All skills</button><button aria-pressed={only} onClick={() => setOnly(true)}>Gaps only</button>
        </div></div>
        <ul className="demo-gap-list">{(only ? gaps : role.skills).map((skill, index) => <li key={index}>
          <div className="demo-between"><strong>{skill.name}</strong><span className={gap(skill) ? "demo-gap" : "demo-current"}>{gap(skill) ? shortfall(skill) + " short" : "Meets level"}</span></div>
          <div className="demo-track" role="img" aria-label={"Level " + skill.current + " current, level " + skill.required + " required"} style={{ "--now": skill.current / 5, "--need": skill.required * 20 + "%", "--start": skill.current * 20 + "%" } as CSSProperties}><i /><i /><i /></div>
        </li>)}</ul>
      </div>
    </div>
  </section>;
}

function Roadmap({ role, open, setOpen, practice, toggleDay }: { role: Role; open: number | null; setOpen: (index: number | null) => void; practice: boolean[]; toggleDay: (index: number) => void }) {
  let streak = 0;
  let consecutive = 0;
  for (const day of practice) {
    consecutive = day ? consecutive + 1 : 0;
    streak = Math.max(streak, consecutive);
  }
  return <section className="demo-wrap demo-section" id="roadmap">
    <h2>Learning roadmap</h2>
    <div className="demo-columns demo-roadmap-columns">
      <div className="demo-panel demo-stages">{roadmap(role).map((skill, index) => <article key={skill.name}>
        <button aria-expanded={open === index} aria-controls={"demo-week-" + index} onClick={() => setOpen(open === index ? null : index)}>
          <small className="demo-mono">Week {index + 1}</small>
          <span><strong>{skill.name}</strong><small>L{skill.current} {ladder[skill.current - 1].title} to L{skill.required} {ladder[skill.required - 1].title}</small></span>
          <small>{gap(skill) * 6} hrs est.</small><span aria-hidden="true">{open === index ? "−" : "+"}</span>
        </button>
        <ol hidden={open !== index} id={"demo-week-" + index}>
          <li><b className="demo-current">Day 1 · Official</b><p>Review the target descriptor. {skill.official}</p></li>
          <li><b className="demo-ai">Days 2 to 4 · AI suggestion</b><p>{skill.tip}</p></li>
          <li><b className="demo-current">Day 5 assessment · Official</b><p>Demonstrate the target descriptor and record evidence for review.</p></li>
        </ol>
      </article>)}</div>
      <div className="demo-panel demo-detail demo-streak">
        <h3>Practice streak</h3><strong aria-live="polite">{streak} {streak === 1 ? "day" : "days"}</strong>
        <p>Mark the days you practised this week.</p>
        <div className="demo-days">{days.map((day, index) => <button key={day} aria-label={day} aria-pressed={practice[index]} onClick={() => toggleDay(index)}>{day[0]}</button>)}</div>
        <progress value={practice.filter(Boolean).length} max={7} aria-label="Practice days marked this week" />
      </div>
    </div>
  </section>;
}

const comparison = [
  ["Role requirements by proficiency level", "Manual", "—", "Built in"],
  ["Employee versus role gap", "Manual", "—", "Built in"],
  ["Learning path from the gap", "Manual", "Course sequences", "Gap-based stages"],
  ["Official and AI content clearly labelled", "Manual", "Varies", "Separate by design"],
  ["Streaks and role readiness", "Manual", "Course progress", "Both views"],
];

function WhySection() {
  return <section className="demo-wrap demo-section" id="why">
    <h2>Why RSF <small className="demo-mono">Role Skill Framework</small></h2>
    <div className="demo-why">{[
      ["Official stays official", "See what the framework requires and which practice ideas come from AI.", "M6 3h8l4 4v14H6z M9 12h6m-6 4h6"],
      ["The gap is the interface", "Read the employee’s current level next to the level the role demands.", "M4 19h16 M6 15v-4m6 4V7m6 8V4"],
      ["A plan, not a list", "Start with mandatory gaps and work toward specific proficiency levels.", "M5 17h4v-4h4V9h4V5h3"],
    ].map(([title, description, path]) => <article className="demo-panel demo-detail demo-lift" key={title}>
      <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true"><path d={path} /></svg>
      <h3>{title}</h3><p>{description}</p>
    </article>)}</div>
    <div className="demo-panel demo-table" tabIndex={0} role="region" aria-label="Capability comparison">
      <table><thead><tr>{["Capability", "Static spreadsheets", "Course catalogues", "RSF · Role Skill Framework"].map(title => <th key={title} scope="col">{title}</th>)}</tr></thead>
        <tbody>{comparison.map(([title, ...cells]) => <tr key={title}><th scope="row">{title}</th>{cells.map((cell, index) => <td key={index}>{cell}</td>)}</tr>)}</tbody>
      </table>
    </div>
    <p className="demo-footnote">This comparison describes general product categories.</p>
  </section>;
}

export function CinematicDemo({ fonts }: { fonts: string }) {
  const [role, setRole] = useState(roles[0]);
  const [skill, chooseSkill] = useState(role.skills[0]);
  const [only, setOnly] = useState(false);
  const [open, setOpen] = useState<number | null>(0);
  const [practice, setPractice] = useState<boolean[]>(Array(7).fill(false));
  const { theme, toggleTheme } = useTheme();
  const request = useRef<HTMLDialogElement>(null);

  function chooseRole(next: Role) {
    if (next === role) return;
    setRole(next);
    chooseSkill(next.skills[0]);
    setOpen(0);
  }
  const selection = { role, skill, chooseRole, chooseSkill };

  return <div className={"rsf-demo " + fonts}>
    <header className="demo-wrap demo-nav">
      <Brand />
      <nav aria-label="Demo navigation"><a href="#explorer">Explorer</a><a href="#gap">Gap view</a><a href="#roadmap">Roadmap</a><a href="#why">Why RSF</a></nav>
      <div className="demo-actions"><button className="demo-button" aria-label="Dark mode" aria-pressed={theme === "dark"} onClick={toggleTheme}>{theme === "dark" ? "Dark" : "Light"}</button><a className="demo-button" href="#request-demo">Request a demo</a></div>
    </header>
    <main>
      <HeroRadar {...selection} />
      <div className="demo-marquee" aria-hidden="true"><div>{[0, 1].map(copy => <span key={copy}>{[...categories, ...categories].map((category, index) => <span key={index}>{category}<i /></span>)}</span>)}</div></div>
      <RoleExplorer {...selection} />
      <GapView role={role} only={only} setOnly={setOnly} />
      <Roadmap role={role} open={open} setOpen={setOpen} practice={practice} toggleDay={index => setPractice(previous => previous.map((day, at) => at === index ? !day : day))} />
      <WhySection />
      <section className="demo-wrap demo-section" id="request-demo"><div className="demo-panel demo-cta">
        <h2>Bring your role framework to life.</h2><button className="demo-primary" onClick={() => request.current?.showModal()}>Request a demo</button>
        <dialog ref={request} className="demo-panel demo-detail demo-dialog" aria-labelledby="demo-request-title">
          <h3 id="demo-request-title">Request a demo</h3><p>Demo requests are unavailable in this sample. You can create an account to explore RSF · Role Skill Framework.</p>
          <div className="demo-actions"><Link href="/signup" className="demo-primary">Create an account</Link><form method="dialog"><button className="demo-button">Close</button></form></div>
        </dialog>
      </div></section>
    </main>
    <footer className="demo-wrap demo-footer"><Brand /><p>All roles, skills and employee data shown are sample content.</p></footer>
  </div>;
}


