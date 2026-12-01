# RSF AI Token Monitoring & Consumption Report

| Feature Name | Provider | Model | Input Tokens | Output Tokens | Total Tokens | Provider Calls | Retries | Fallback Reason | Latency (s) | Estimated Cost | DB Retrieval |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :--- | :---: |
| Role Skill Framework Generation | `ollama` | `qwen2.5:1.5b` | 338 | 276 | 614 | 1 | 0 | None | 3.775s | $0.0000 (Local OSS) | `False` |
| Role Framework Retrieval (Cache/DB Hit) | `postgresql` | `relational_disk` | 0 | 0 | 0 | 0 | 0 | None | 0.015s | $0.0000 (PostgreSQL) | `True` |
| Diagnostic Skill Gap & Role Comparison | `deterministic_engine` | `exact_gap_calculator` | 0 | 0 | 0 | 0 | 0 | None | 0.0033s | $0.0000 (Deterministic) | `True` |
| Career Mobility Readiness Scoring | `deterministic_engine` | `readiness_vector_calculator` | 0 | 0 | 0 | 0 | 0 | None | 0.0016s | $0.0000 (Deterministic) | `True` |
| AI Provider Fallback to OpenRouter | `openrouter` | `google/gemini-2.5-flash` | 450 | 310 | 760 | 2 | 1 | Primary AI provider (ollama) failed | 0.037s | $0.000127 | `False` |
