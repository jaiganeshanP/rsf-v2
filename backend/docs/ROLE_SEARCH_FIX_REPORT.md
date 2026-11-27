# Role search and canonical identity

18 November 2026. See `ROOT_CAUSE_ANALYSIS.md` and `audit-evidence/role-baseline.json` for reproduced failures.

Identity now comes from exact organisation roles, approved abbreviation/alias records, exact universal/configured taxonomy entries and explicit normalisation rules. Fuzzy or substring similarity never establishes identity. CHRO and CA have explicit records; PM remains ambiguous. Exact organisation roles and global occupational templates are separate source records; explicit selections retain their selected canonical ID. Organisation-scoped generation does not borrow another tenant’s mappings.

Search returns match classification and supporting record/source metadata. Unknown inputs return no relevant role / clarification with an empty framework, including when arbitrary domain context is supplied. Unsupported offline roles return a clear failure instead of domain-generic skills. Configured administrator-created taxonomy roles remain supported.

The new regression suite covers CHRO, CFO, CEO, CTO, CA, Chartered Accountant, Accountant, HRBP, SDE, PM, Backend Developer, Python Developer, Clinical Data Analyst, Electrical Engineer, Video Editor and random strings, plus invalid IDs, published mapping preservation, synthetic evidence exclusion and ID consistency. Test outputs are in `audit-evidence/role-generation-final-tests.txt`, `management-final-batches.txt` and the latest complete pytest output/XML.

Frontend edits clear old selections. Generated snapshot detail/export enforce ownership/tenant access; CSV includes Canonical Role ID while retaining Pixel ID as the first column. Exports use authenticated fetches.

Limitations: role identity does not mean an evidence-supported framework exists. CHRO/Chartered Accountant/Electrical Engineer may resolve correctly while offline generation refuses because no approved competency template exists. This is a safe, explicit limitation, not a completed occupational coverage claim. Semantic retrieval/embedding integration has not been certified.
