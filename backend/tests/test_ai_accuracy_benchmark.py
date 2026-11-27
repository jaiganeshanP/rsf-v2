from __future__ import annotations

import json
import sys
from pathlib import Path
import pytest

# Ensure workspace root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.benchmark_ai_accuracy import run_benchmark


@pytest.mark.skipif(__import__("os").environ.get("RUN_LIVE_AI_TESTS") != "1", reason="Live AI benchmark requires an explicitly verified provider")
def test_ai_accuracy_benchmark_meets_95_percent_threshold():
    """Verify AI and keyword recognition benchmark exceeds 95% threshold on critical tasks."""
    metrics = run_benchmark()
    assert metrics["target_met"] is True, f"Benchmark failed target: {metrics}"
    assert metrics["critical_accuracy_pct"] >= 95.0, f"Critical accuracy {metrics['critical_accuracy_pct']}% < 95.0%"
    assert metrics["precision_pct"] >= 90.0
    assert metrics["recall_pct"] >= 90.0
    assert metrics["f1_score_pct"] >= 90.0
    assert metrics["skill_mapping_accuracy_pct"] >= 95.0
