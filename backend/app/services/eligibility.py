from __future__ import annotations

from dataclasses import dataclass

from .cluster import ClusterScore, best_cluster_score_for_requirements
from .grades import grade_meets_minimum
from .requirements import ParsedRequirement, choose_best_subjects_for_requirements


@dataclass(frozen=True)
class EligibilityResult:
    status: str
    reasons: tuple[str, ...]
    cluster_score: ClusterScore | None
    selected_subjects: tuple[str, ...]


def classify_by_cutoff(cluster_score: float | None, cutoff: float | None) -> str:
    if cluster_score is None or cutoff is None:
        return "unknown"
    margin = cluster_score - cutoff
    if margin >= 0:
        return "eligible"
    if margin >= -3:
        return "borderline"
    if margin >= -6:
        return "stretch"
    return "not_eligible"


def evaluate_degree_programme(
    grades: dict[str, str],
    requirements: ParsedRequirement,
    cutoff: float | None = None,
    mean_grade: str | None = None,
    minimum_mean_grade: str = "C+",
) -> EligibilityResult:
    reasons: list[str] = []
    if mean_grade is not None and not grade_meets_minimum(mean_grade, minimum_mean_grade):
        reasons.append(f"Mean grade below {minimum_mean_grade}")

    selected, unmet = choose_best_subjects_for_requirements(grades, requirements)
    if unmet:
        reasons.append("One or more subject requirements are not met")

    cluster_score = best_cluster_score_for_requirements(grades, requirements)
    status = classify_by_cutoff(cluster_score.score if cluster_score else None, cutoff)
    if reasons:
        status = "not_eligible"
    if status == "unknown" and not reasons:
        status = "eligible_requirements_only"

    return EligibilityResult(status, tuple(reasons), cluster_score, tuple(selected))
