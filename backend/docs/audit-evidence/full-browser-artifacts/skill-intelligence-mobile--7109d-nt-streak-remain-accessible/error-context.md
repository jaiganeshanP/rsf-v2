# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: skill-intelligence.spec.ts >> mobile sidebar and current streak remain accessible
- Location: e2e/skill-intelligence.spec.ts:32:1

# Error details

```
Test timeout of 60000ms exceeded.
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - banner [ref=e2]:
    - generic [ref=e3]:
      - link "Role Skill Framework" [ref=e4] [cursor=pointer]:
        - /url: /
        - generic [ref=e11]: ROLESKILL FRAMEWORK
      - generic [ref=e13]:
        - button "Start tutorial tour" [ref=e14] [cursor=pointer]
        - button "Switch to dark theme" [ref=e18] [cursor=pointer]
        - button "Customize theme" [ref=e21] [cursor=pointer]
        - link "0 day learning streak" [ref=e28] [cursor=pointer]:
          - /url: /learning/streaks
          - generic [ref=e32]: "0"
        - generic "Rahul Sharma (Demo)" [ref=e33]:
          - generic [aria-hidden] [ref=e34]: RS
          - button "Sign out" [ref=e36] [cursor=pointer]
        - button "Open navigation menu" [ref=e40] [cursor=pointer]
  - button "Open Next.js Dev Tools" [ref=e47] [cursor=pointer]
  - alert [ref=e51]
  - generic [ref=e52]:
    - button "Open sidebar" [ref=e53] [cursor=pointer]
    - main [ref=e57]:
      - generic [ref=e58]:
        - generic [ref=e59]:
          - generic [ref=e60]:
            - generic [ref=e61]:
              - link "RoleSkill Framework" [ref=e62] [cursor=pointer]:
                - /url: /
              - generic [ref=e63]: /
              - generic [ref=e64]: Assessment Portal
            - heading "Formal Skill Assessments & Certifications" [level=1] [ref=e65]
            - paragraph [ref=e70]: Take official skill evaluations, complete assigned certifications, and earn verified proficiency badges.
          - link "Daily Learning Tasks" [ref=e72] [cursor=pointer]:
            - /url: /learning/tasks
        - generic [ref=e77]:
          - generic [ref=e78]:
            - text: Assigned Assessments
            - paragraph [ref=e79]: "1"
            - paragraph [ref=e80]: Awaiting your completion
          - generic [ref=e81]:
            - text: Available Catalog
            - paragraph [ref=e82]: "1"
            - paragraph [ref=e83]: Official org assessments
          - generic [ref=e84]:
            - text: Scheduled Sessions
            - paragraph [ref=e85]: "1"
            - paragraph [ref=e86]: Time-windowed exams
          - generic [ref=e87]:
            - text: Verified Rule
            - paragraph [ref=e88]:
              - generic [ref=e92]: Anti-Degradation
            - paragraph [ref=e93]: Verified levels never downgraded
        - generic [ref=e94]:
          - button "Assigned to Me (1)" [ref=e95] [cursor=pointer]
          - button "Assessment Catalog (1)" [ref=e99] [cursor=pointer]
          - button "Scheduled Windows (1)" [ref=e104] [cursor=pointer]
        - generic [ref=e110]:
          - generic [ref=e111]:
            - generic [ref=e112]:
              - generic [ref=e113]:
                - text: EXAM
                - heading "Financial Data Analytics Certification Exam" [level=3] [ref=e114]
              - generic [ref=e115]: Mandatory
            - generic [ref=e116]:
              - generic [ref=e121]:
                - text: "Duration:"
                - strong [ref=e122]: 30 mins
              - generic [ref=e127]:
                - text: "Passing:"
                - strong [ref=e128]: 70%
              - generic [ref=e133]:
                - text: "Attempts:"
                - strong [ref=e134]: 0 / 10
              - generic [ref=e138]:
                - text: "Due:"
                - strong [ref=e139]: 12/18/2026
          - generic [ref=e140]:
            - generic [ref=e141]: 10 attempt(s) remaining
            - button "Start Assessment" [ref=e142] [cursor=pointer]
```