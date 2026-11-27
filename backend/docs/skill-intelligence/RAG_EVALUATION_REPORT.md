# RAG evaluation — 17 November 2026

Status: NOT VERIFIED for production retrieval accuracy and generation grounding.

Existing generation retrieves database role mappings and supporting market evidence. AI requirements now remain Needs Review even when job postings support them. Supporting references remain in market_evidence; source mapping references and timestamps are separately exposed.

The six-industry identity fixture does not exercise RAG retrieval and must not be used as a RAG accuracy score. No approved corpus, SME relevance judgments or independent role/level gold set was supplied. Consequently retrieval recall, role classification accuracy, proficiency agreement and unsupported recommendation rate are not reported as accuracy percentages.

Next evaluation requires frozen source/corpus versions, allowed-source policy outcomes, retrieved document IDs, generated rows and reviewer labels for each role. CFO, Junior Associate and Senior Specialist require explicit industry/seniority-specific approved mappings before an end-to-end correctness claim can be made.
