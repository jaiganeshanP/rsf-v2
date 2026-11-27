"""Run local synthetic identity regression evaluation; never imply production accuracy."""
import json
from pathlib import Path
from types import SimpleNamespace

from app.services.skill_identity import resolve_skill


def evaluate(dataset: dict) -> dict:
    catalog = [SimpleNamespace(**skill) for skill in dataset["catalog"]]
    true_positive = predicted_count = expected_count = duplicate_count = raw_matches = unsupported = 0
    cases = []
    for case in dataset["cases"]:
        matched = [resolve_skill(term, catalog)[0] for term in case["suggestions"]]
        names = [skill.name for skill in matched if skill]
        predicted, expected = set(names), set(case["expected_skills"])
        true_positive += len(predicted & expected)
        predicted_count += len(predicted)
        expected_count += len(expected)
        duplicate_count += len(names) - len(predicted)
        raw_matches += len(names)
        unsupported += sum(skill is None for skill in matched)
        cases.append({"industry": case["industry"], "role": case["role"],
                      "matched_skills": sorted(predicted), "expected_skills": sorted(expected)})
    return {
        "dataset_status": dataset["status"], "case_count": len(cases),
        "scope": "Synthetic skill identity fixtures only; no role generation or RAG accuracy claim",
        "skill_precision": true_positive / predicted_count if predicted_count else None,
        "skill_recall": true_positive / expected_count if expected_count else None,
        "duplicate_rate_before_deduplication": duplicate_count / raw_matches if raw_matches else None,
        "unsupported_candidate_count": unsupported,
        "unsupported_recommendation_rate": None,
        "role_classification_accuracy": None, "proficiency_level_agreement": None,
        "unmeasured_reason": "Requires reviewed role requirements, levels, and generated recommendation outputs",
        "cases": cases,
    }


if __name__ == "__main__":
    dataset = json.loads((Path(__file__).resolve().parents[1] / "evaluation/skill_identity_cases.json").read_text())
    print(json.dumps(evaluate(dataset), indent=2))
