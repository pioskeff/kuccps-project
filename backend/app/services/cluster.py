from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from math import sqrt

from .grades import best_7_aggregate_points, grade_meets_minimum, grade_points, normalize_grades
from .requirements import ParsedRequirement, RequirementGroup, SubjectAlternative


@dataclass(frozen=True)
class ClusterScore:
    score: float
    raw_cluster_points: int
    aggregate_points: int
    subjects_used: tuple[str, ...]


def weighted_cluster_score(raw_cluster_points: int, aggregate_points: int) -> float:
    if raw_cluster_points < 0 or raw_cluster_points > 48:
        raise ValueError("raw_cluster_points must be between 0 and 48")
    if aggregate_points < 0 or aggregate_points > 84:
        raise ValueError("aggregate_points must be between 0 and 84")
    return round(sqrt((raw_cluster_points / 48) * (aggregate_points / 84)) * 48, 3)


def calculate_fixed_cluster_score(grades: dict[str, str], subject_codes: list[str]) -> ClusterScore:
    if len(subject_codes) != 4:
        raise ValueError("Cluster score requires exactly 4 subjects")
    normalized = normalize_grades(grades)
    aggregate = best_7_aggregate_points(normalized)
    raw = 0
    used = []
    for code in subject_codes:
        if code not in normalized:
            raise ValueError(f"Missing cluster subject: {code}")
        raw += grade_points(normalized[code])
        used.append(code)
    return ClusterScore(weighted_cluster_score(raw, aggregate), raw, aggregate, tuple(used))


def best_cluster_score_for_requirements(grades: dict[str, str], requirements: ParsedRequirement) -> ClusterScore | None:
    if len(requirements) != 4:
        return None
    normalized = normalize_grades(grades)
    aggregate = best_7_aggregate_points(normalized)

    candidate_groups = [_valid_alternatives(normalized, group) for group in requirements]
    if any(not group for group in candidate_groups):
        return None

    best: ClusterScore | None = None
    for candidate in product(*candidate_groups):
        codes = tuple(alternative.code for alternative in candidate)
        if len(set(codes)) != len(codes):
            continue
        raw = sum(grade_points(normalized[code]) for code in codes)
        score = ClusterScore(weighted_cluster_score(raw, aggregate), raw, aggregate, codes)
        if best is None or score.raw_cluster_points > best.raw_cluster_points:
            best = score
    return best


def _valid_alternatives(grades: dict[str, str], group: RequirementGroup) -> list[SubjectAlternative]:
    valid = []
    for alternative in group.alternatives:
        if alternative.code in grades and grade_meets_minimum(grades[alternative.code], alternative.minimum_grade):
            valid.append(alternative)
    return valid
