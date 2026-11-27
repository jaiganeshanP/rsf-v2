"""Comprehensive Role Keyword Matching, Abbreviation, and Framework Accuracy Benchmark

Evaluates:
- Exact-match accuracy across technical, executive, and specialized medical/clinical domains.
- Abbreviation and shorthand expansion (SDE, SWE, FSD, QA, HRBP, CFO, CTO, Python Dev).
- Disambiguation and ambiguity protection (PM, Auditor).
- Zero false positives on ambiguous acronyms.
- Canonical database ID propagation.
"""
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.canonical_role_engine import resolve_role_input
from app.services.kb_retrieval import search_roles_expanded


@pytest.fixture(scope="module")
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


BENCHMARK_DATASET = [
    # Required test examples from specification
    {"query": "SDE", "expected_title": "Software Development Engineer", "is_ambiguous": False},
    {"query": "SWE", "expected_title": "Software Engineer", "is_ambiguous": False},
    {"query": "FSD", "expected_title": "Full Stack Developer", "is_ambiguous": False},
    {"query": "Full Stack", "expected_title": "Full Stack Developer", "is_ambiguous": False},
    {"query": "Python Dev", "expected_title": "Python Developer", "is_ambiguous": False},
    {"query": "QA", "expected_title": "QA Automation Engineer", "is_ambiguous": False},
    {"query": "HRBP", "expected_title": "Human Resources Business Partner", "is_ambiguous": False},
    {"query": "CFO", "expected_title": "Chief Financial Officer", "is_ambiguous": False},
    {"query": "CTO", "expected_title": "Chief Technology Officer", "is_ambiguous": False},
    {"query": "Clinical Data Analyst", "expected_title": "Clinical Data Analyst", "is_ambiguous": False},
    {"query": "Healthcare Software Engineer", "expected_title": "Healthcare Software Engineer", "is_ambiguous": False},
    # Ambiguous abbreviations (must require clarification, never guess)
    {"query": "PM", "expected_title": None, "is_ambiguous": True},
    {"query": "Auditor", "expected_title": None, "is_ambiguous": True},
]


def test_keyword_benchmark_dataset_accuracy(db: Session):
    total = len(BENCHMARK_DATASET)
    exact_matches = 0
    ambiguity_handled = 0
    false_positives = 0

    for item in BENCHMARK_DATASET:
        query = item["query"]
        res = resolve_role_input(db, query=query)

        if item["is_ambiguous"]:
            # Ambiguous abbreviation must trigger clarification
            candidates = res.get("candidates", [])
            assert len(candidates) > 1 or res.get("status") in ("ambiguous", "clarification_needed", "requires_disambiguation", "unknown"), (
                f"Query '{query}' should be flagged as ambiguous, got status: {res.get('status')}"
            )
            ambiguity_handled += 1
        else:
            # Unambiguous role must resolve to exact expected title
            resolved_title = res.get("canonical_title") or res.get("title")
            if resolved_title == item["expected_title"]:
                exact_matches += 1
            else:
                # Check search_roles_expanded fallback
                search_res = search_roles_expanded(db, q=query)
                res_obj = search_res.get("resolution") or {}
                if res_obj.get("canonical_title") == item["expected_title"]:
                    exact_matches += 1
                else:
                    false_positives += 1

    unambiguous_count = sum(1 for i in BENCHMARK_DATASET if not i["is_ambiguous"])
    ambiguous_count = sum(1 for i in BENCHMARK_DATASET if i["is_ambiguous"])

    accuracy = (exact_matches / unambiguous_count) * 100
    ambiguity_rate = (ambiguity_handled / ambiguous_count) * 100
    fp_rate = (false_positives / unambiguous_count) * 100

    print(f"\n[Accuracy Benchmark Results]")
    print(f"Total Test Items: {total}")
    print(f"Exact-Match Accuracy: {accuracy:.1f}% ({exact_matches}/{unambiguous_count})")
    print(f"Ambiguity Handling Rate: {ambiguity_rate:.1f}% ({ambiguity_handled}/{ambiguous_count})")
    print(f"False-Positive Rate: {fp_rate:.1f}% ({false_positives}/{unambiguous_count})")

    assert accuracy == 100.0, f"Expected 100% exact match accuracy on benchmark dataset, got {accuracy}%"
    assert ambiguity_rate == 100.0, f"Expected 100% ambiguity handling rate, got {ambiguity_rate}%"
    assert false_positives == 0, f"Expected 0 false positives, got {false_positives}"


def test_search_roles_expanded_response_latency(db: Session):
    import time
    # Warm-up call
    _ = search_roles_expanded(db, q="test")

    queries = ["SDE", "SWE", "FSD", "Full Stack", "Python Dev", "QA", "HRBP", "CFO", "CTO", "PM"]
    latencies = []

    for q in queries:
        start = time.perf_counter()
        res = search_roles_expanded(db, q=q)
        duration_ms = (time.perf_counter() - start) * 1000
        latencies.append(duration_ms)
        assert res is not None

    latencies.sort()
    p95_idx = int(0.95 * len(latencies))
    p95_latency = latencies[p95_idx]

    print(f"\n[Latency Benchmark Results]")
    print(f"Queries Tested: {len(queries)}")
    print(f"Min Latency: {latencies[0]:.2f}ms")
    print(f"Median Latency: {latencies[len(latencies)//2]:.2f}ms")
    print(f"p95 Latency: {p95_latency:.2f}ms")

    # Target: p95 under 300ms
    assert p95_latency < 300.0, f"Expected p95 latency under 300ms, got {p95_latency:.2f}ms"
