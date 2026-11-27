# Business Logic & Mathematical Reference

**Project:** Role Skill Framework (RSF)  
**Status:** Certified Business Logic Reference  
**Auditor:** Lead Enterprise Architect  

---

## 1. Skill Gap Analysis Formula

For an employee $E$ evaluating required skill $S$ for role $R$:
$$\text{Required Level: } L_{\text{req}} \in \{1, 2, 3, 4, 5\}$$
$$\text{Verified Level: } L_{\text{actual}} \in \{0, 1, 2, 3, 4, 5\} \quad (\text{null / unassessed} \to 0)$$

$$\text{Skill Gap}(S) = \max\left(0, L_{\text{req}} - L_{\text{actual}}\right)$$
$$\text{Is Met}(S) = (L_{\text{actual}} \ge L_{\text{req}})$$

---

## 2. Career Readiness Calculation

The Career Readiness Score represents the percentage of required skills in the target role that the employee has verified at or above the required proficiency:

$$\text{Readiness Score (\%)} = \left( \frac{\sum_{S \in R} \mathbb{I}(\text{Is Met}(S))}{|R|} \right) \times 100$$

### Readiness Bands:
- **Ready Now:** $\text{Readiness} \ge 90\%$
- **Ready in 6–12 Months:** $70\% \le \text{Readiness} < 90\%$
- **Ready in 12–24 Months:** $50\% \le \text{Readiness} < 70\%$
- **Long-term / Stretch:** $\text{Readiness} < 50\%$

---

## 3. Independence of Career Readiness and Defined Path

A critical finding from Friday's stakeholder audit was the reported discrepancy:
- **Primary Target (BI Analyst):** 9.1% Readiness, Defined Path.
- **Secondary Target (AML Analyst):** 33.3% Readiness, No Defined Path.

### Root Cause & Mathematical Proof:
1. **Career Readiness** is an individual employee metric derived from `employee_skill_assessments` compared against `role_skill_mappings`.
   - Employee `E001` targets `R002` (BI Analyst). Target role requires 11 skills. Employee meets 1 skill:
     $$\text{Readiness} = \frac{1}{11} \times 100 = 9.09\% \approx 9.1\%$$
   - Employee `E001` targets `R008` (AML Analyst). Target role requires 6 skills. Employee meets 2 skills:
     $$\text{Readiness} = \frac{2}{6} \times 100 = 33.33\% \approx 33.3\%$$

2. **Defined Path (`has_defined_path`)** is an organizational career architecture property query in PostgreSQL:
   ```python
   select(CareerPath).where(
       CareerPath.from_role_id == employee.role_id,
       CareerPath.to_role_id == target_role_id,
       CareerPath.status == "Published",
   )
   ```
   - For `R002` (BI Analyst), an official career path was published by HR in `career_paths` $\to \mathbf{True}$.
   - For `R008` (AML Analyst), no row exists in `career_paths` $\to \mathbf{False}$ (spontaneous cross-functional move).

**Conclusion:** Career Readiness and Defined Path are orthogonal and independent concepts. Changing labels merely to force artificial consistency would falsify legitimate organizational career ladders.

---

## 4. Assessment Engine Scoring & Level Bounding

Objective assessments (MCQs) are scored deterministically:
$$\text{Score (\%)} = \left(\frac{N_{\text{correct}}}{N_{\text{total}}}\right) \times 100$$
$$\text{Passed} = (\text{Score} \ge \text{Pass Threshold (typically 80\%)})$$

### Level Bounding Rule:
Passing an assessment only certifies proficiency up to the target level of the assessment attempt ($\text{Target Level } L_{\text{target}}$):
$$\text{New Level} = \min\left(L_{\text{target}}, L_{\text{assessment}}\right)$$
An employee cannot achieve Expert (L5) from an assessment designed and calibrated for Intermediate (L3). Furthermore, anti-degradation logic protects existing higher verified ratings:
$$\text{Verified Level} = \max\left(L_{\text{existing\_verified}}, L_{\text{new\_verified}}\right)$$

---

## 5. Learning Activity vs. Verified Competency

Completing learning coursework or tasks updates educational progress:
$$\text{Learning Progress} \to \text{Completed}$$
$$\Delta(\text{Verified Skill Proficiency}) = 0$$
Verified competency strictly requires formal assessment evidence or authorized manager validation.

---

## 6. Maker-Checker Dual Authorization Governance

To guarantee corporate compliance and prevent self-dealing:
$$\text{Can Approve Proposal}(U, P) \iff (U.\text{has\_permission}("mapping:approve") \land U.\text{id} \ne P.\text{requested\_by})$$
Super Admins and Platform Admins retain emergency override privileges; all other administrative users attempting to approve their own submissions receive `HTTP 403 Forbidden`.

