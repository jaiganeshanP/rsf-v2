# RBAC matrix — 17 November 2026

| Capability | Employee | Manager | HR / Org admin | Platform / Super admin |
|---|---|---|---|---|
| Evidence / claims / gaps / roadmap | Own records | Own + direct team | Own organisation | Explicit employee across organisations |
| Read diagnostic / evidence details | Own records | Own + direct team | Own organisation | Explicit employee |
| Evaluate diagnostic into verified result | Denied | Direct team, assessment:validate | Own organisation, assessment:validate | assessment:validate |
| Verify employment | Denied | Denied | Own organisation | Allowed |
| Skill catalog | Authenticated | Authenticated | Authenticated | Authenticated |
| Target role catalog | Own organisation | Own organisation | Own organisation | All organisations |
| Framework governance navigation | Hidden | Hidden | Permission-dependent | approval:write |
| Workforce/data/source navigation | Hidden | Permission-dependent | Permission-dependent | Permission-dependent |

The validation router checks employee identity, tenant, direct-team membership and assessor permission. Diagnostic attempts must match the diagnostic's employee, assessment and company. Recognition and mobility services reject an employee/target-role company mismatch even for a globally authorised caller.

Navigation is presentation only. Existing employee preview remains a separate read-only endpoint; existing preview browser tests passed in the initial run. A new responsive sidebar uses permission-filtered links. The global header remains shared and retains the employee's actual streak query.

Limits: this is the changed validation-module policy plus existing application permissions, not a claim that every endpoint in the application has been independently audited. See raw test outputs for verified coverage.
