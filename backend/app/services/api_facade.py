from __future__ import annotations

from .basket_strategy import build_basket_strategy
from .cutoffs import latest_trend
from .data_loader import find_degree_programme, load_degree_programmes, load_diploma_requirement_blocks, search_text_matches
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
        "cutoff_2024": row.get("cutoff_2024"),
        "cutoff_2023": row.get("cutoff_2023"),
        "cutoff_2022": row.get("cutoff_2022"),
        "cutoffs": row.get("cutoffs"),
        "cutoff_trend": latest_trend(row),
        "requirements": [requirement_group_to_dict(group) for group in requirements],
        "source_page": row.get("source_page"),
        "confidence": row.get("confidence", "unknown"),
    }


def list_degree_programmes(limit: int = 100, query: str | None = None) -> list[dict]:
    rows = [row for row in load_degree_programmes() if search_text_matches(row, query)]
    return [degree_programme_summary(row) for row in rows[:limit]]


def get_degree_programme_detail(programme_code: str) -> dict | None:
    row = find_degree_programme(programme_code)
    if row is None:
        return None
    return {
        **degree_programme_summary(row),
        "raw_requirement_text": row.get("raw_requirement_text"),
        "raw_text": row.get("raw_text"),
        "warnings": row.get("warnings", []),
    }


def _row_matches_filters(row: dict, institution: str | None, trend: str) -> bool:
    if institution and institution.casefold() not in str(row.get("institution_name", "")).casefold():
        return False
    if trend != "all":
        row_trend = latest_trend(row)["direction"]
        if row_trend != trend:
            return False
    return True


def _eligibility_explanation(result: str, row: dict, reasons: list[str]) -> str:
    if reasons:
        return "; ".join(reasons)
    if result == "eligible":
        return "Your calculated cluster score meets or beats the latest cutoff."
    if result == "borderline":
        return "You are within 3 points of the latest cutoff; this is possible but competitive."
    if result == "stretch":
        return "You are within 6 points of the latest cutoff; keep it as an ambitious option."
    if result == "eligible_requirements_only":
        return "You meet the listed minimum subject requirements; this row does not expose a full 4-subject cluster for cutoff comparison."
    if result == "unknown":
        return "There is not enough cutoff or cluster data to classify this programme confidently."
    return "Your grades do not currently meet the listed requirements or cutoff band."


def evaluate_degree_programmes(
    grades: dict[str, str],
    *,
    limit: int = 50,
    include_not_eligible: bool = False,
    mean_grade: str | None = None,
    query: str | None = None,
    status: str = "all",
    institution: str | None = None,
    trend: str = "all",
) -> dict:
    academic_profile = build_academic_profile(grades)
    effective_mean_grade = mean_grade or academic_profile["mean_grade_band"]
    rows = [
        row
        for row in load_degree_programmes()
        if search_text_matches(row, query) and _row_matches_filters(row, institution, trend)
    ]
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
        if status != "all" and evaluation.status != status:
            continue
        summary = degree_programme_summary(row)
        cluster_score = evaluation.cluster_score
        reasons = list(evaluation.reasons)
        results.append(
            {
                **summary,
                "status": evaluation.status,
                "reasons": reasons,
                "explanation": _eligibility_explanation(evaluation.status, row, reasons),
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


def recommend_basket(grades: dict[str, str], programme_codes: list[str], mean_grade: str | None = None) -> dict:
    academic_profile = build_academic_profile(grades)
    selected = []
    missing = []
    seen_codes = []
    for code in programme_codes:
        if code not in seen_codes:
            seen_codes.append(code)

    for code in seen_codes:
        row = find_degree_programme(code)
        if row is None:
            missing.append(code)
            continue
        requirements = from_extracted_subject_requirements(row.get("subject_requirements", []))
        evaluation = evaluate_degree_programme(
            grades,
            requirements,
            cutoff=row.get("cutoff_2024") or row.get("cutoff_2023"),
            mean_grade=mean_grade or academic_profile["mean_grade_band"],
        )
        summary = degree_programme_summary(row)
        cluster_score = evaluation.cluster_score
        reasons = list(evaluation.reasons)
        selected.append(
            {
                **summary,
                "status": evaluation.status,
                "reasons": reasons,
                "explanation": _eligibility_explanation(evaluation.status, row, reasons),
                "cluster_score": cluster_score.score if cluster_score else None,
                "raw_cluster_points": cluster_score.raw_cluster_points if cluster_score else None,
                "aggregate_points": cluster_score.aggregate_points if cluster_score else None,
                "subjects_used": list(cluster_score.subjects_used) if cluster_score else list(evaluation.selected_subjects),
            }
        )

    strategy = build_basket_strategy(selected)
    warnings = list(strategy["warnings"])
    if missing:
        warnings.append(f"Programme codes not found: {', '.join(missing)}")
    return {
        "academic_profile": academic_profile,
        "slots": strategy["slots"],
        "risk_level": strategy["risk_level"],
        "warnings": warnings,
        "selected_count": strategy["selected_count"],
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
                "cutoff_2024": None,
                "cutoff_2023": None,
                "cutoff_2022": None,
                "cutoffs": None,
                "cutoff_trend": {"direction": "unknown", "delta": None, "label": "trend unknown"},
                "requirements": [],
                "source_page": block.get("source_page"),
                "confidence": block.get("confidence", "unknown"),
            }
            if search_text_matches(row, query):
                results.append(row)
            if len(results) >= limit:
                return results
    return results
