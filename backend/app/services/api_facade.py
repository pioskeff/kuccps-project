from __future__ import annotations

from .data_loader import load_degree_programmes, load_diploma_requirement_blocks, search_text_matches
from .eligibility import evaluate_degree_programme
from .grades import best_7_aggregate_points, best_subjects_by_points, mean_grade_band, normalize_grades
from .requirements import from_extracted_subject_requirements, requirement_group_to_dict
from .subjects import SUBJECTS


def get_subject_catalog() -> list[dict]:
    return [
        {
            "code": subject.code,
            "name": subject.name,
            "group": subject.group,
            "aliases": list(subject.aliases),
        }
        for subject in SUBJECTS.values()
    ]


def build_academic_profile(grades: dict[str, str]) -> dict:
    normalized = normalize_grades(grades)
    return {
        "aggregate_points": best_7_aggregate_points(normalized),
        "mean_grade_band": mean_grade_band(normalized),
        "best_7_subjects": [
            {"code": code, "grade": grade, "points": points}
            for code, grade, points in best_subjects_by_points(normalized)
        ],
    }


def degree_programme_summary(row: dict) -> dict:
    requirements = from_extracted_subject_requirements(row.get("subject_requirements", []))
    return {
        "programme_code": row["programme_code"],
        "institution_name": row["institution_name"],
        "programme_name": row["programme_name"],
        "level": "degree",
        "category": None,
        "cutoff_2023": row.get("cutoff_2023"),
        "cutoff_2022": row.get("cutoff_2022"),
        "requirements": [requirement_group_to_dict(group) for group in requirements],
        "source_page": row.get("source_page"),
        "confidence": row.get("confidence", "unknown"),
    }


def list_degree_programmes(limit: int = 100, query: str | None = None) -> list[dict]:
    rows = [row for row in load_degree_programmes() if search_text_matches(row, query)]
    return [degree_programme_summary(row) for row in rows[:limit]]


def evaluate_degree_programmes(
    grades: dict[str, str],
    *,
    limit: int = 50,
    include_not_eligible: bool = False,
    mean_grade: str | None = None,
    query: str | None = None,
) -> dict:
    academic_profile = build_academic_profile(grades)
    effective_mean_grade = mean_grade or academic_profile["mean_grade_band"]
    rows = [row for row in load_degree_programmes() if search_text_matches(row, query)]
    results = []

    for row in rows:
        requirements = from_extracted_subject_requirements(row.get("subject_requirements", []))
        evaluation = evaluate_degree_programme(
            grades,
            requirements,
            cutoff=row.get("cutoff_2023"),
            mean_grade=effective_mean_grade,
        )
        if not include_not_eligible and evaluation.status == "not_eligible":
            continue
        summary = degree_programme_summary(row)
        cluster_score = evaluation.cluster_score
        results.append(
            {
                **summary,
                "status": evaluation.status,
                "reasons": list(evaluation.reasons),
                "cluster_score": cluster_score.score if cluster_score else None,
                "raw_cluster_points": cluster_score.raw_cluster_points if cluster_score else None,
                "aggregate_points": cluster_score.aggregate_points if cluster_score else None,
                "subjects_used": list(cluster_score.subjects_used) if cluster_score else list(evaluation.selected_subjects),
            }
        )
        if len(results) >= limit:
            break

    return {
        "academic_profile": academic_profile,
        "results": results,
        "total_considered": len(rows),
        "total_returned": len(results),
    }


def list_diploma_blocks(limit: int = 100, query: str | None = None) -> list[dict]:
    results = []
    for block in load_diploma_requirement_blocks():
        for programme in block.get("programmes", []):
            row = {
                "programme_code": f"DIP-{len(results) + 1:04d}",
                "institution_name": "Various TVET/KUCCPS institutions",
                "programme_name": programme,
                "level": "diploma",
                "category": block["category"],
                "cutoff_2023": None,
                "cutoff_2022": None,
                "requirements": [],
                "source_page": block.get("source_page"),
                "confidence": block.get("confidence", "unknown"),
            }
            if search_text_matches(row, query):
                results.append(row)
            if len(results) >= limit:
                return results
    return results
