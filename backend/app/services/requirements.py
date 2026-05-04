from __future__ import annotations

import re
from dataclasses import dataclass

from .grades import grade_meets_minimum, grade_points, normalize_grade
from .subjects import SUBJECTS, normalize_subject_code


@dataclass(frozen=True)
class SubjectAlternative:
    code: str
    minimum_grade: str


@dataclass(frozen=True)
class RequirementGroup:
    alternatives: tuple[SubjectAlternative, ...]


ParsedRequirement = tuple[RequirementGroup, ...]

GRADE_RE = r"A-|B\+|B-|C\+|C-|D\+|D-|A|B|C|D|E"
PDF_REQUIREMENT_RE = re.compile(
    rf"((?:[A-Z][A-Z ]{{1,8}}\(\d{{3}}\)(?:/[A-Z][A-Z ]{{1,8}}\(\d{{3}}\))*))\s*:\s*({GRADE_RE})"
)


def from_extracted_subject_requirements(items: list[dict]) -> ParsedRequirement:
    groups = []
    for item in items:
        minimum_grade = normalize_grade(item["minimum_grade"])
        alternatives = []
        for alternative in item.get("alternatives", []):
            alternatives.append(SubjectAlternative(normalize_subject_code(alternative["code"]), minimum_grade))
        if alternatives:
            groups.append(RequirementGroup(tuple(alternatives)))
    return tuple(groups)


def parse_pdf_requirement_text(text: str) -> ParsedRequirement:
    groups = []
    compact = re.sub(r"\s+", " ", text)
    for match in PDF_REQUIREMENT_RE.finditer(compact):
        minimum_grade = normalize_grade(match.group(2))
        alternatives = []
        for raw_subject in match.group(1).split("/"):
            subject_match = re.match(r"(?P<abbr>[A-Z][A-Z ]{1,8})\((?P<code>\d{3})\)", raw_subject.strip())
            if subject_match:
                alternatives.append(SubjectAlternative(normalize_subject_code(subject_match.group("code")), minimum_grade))
        if alternatives:
            groups.append(RequirementGroup(tuple(alternatives)))
    return tuple(groups)


def requirement_group_to_dict(group: RequirementGroup) -> dict:
    return {
        "alternatives": [
            {
                "code": alternative.code,
                "name": SUBJECTS[alternative.code].name,
                "minimum_grade": alternative.minimum_grade,
            }
            for alternative in group.alternatives
        ]
    }


def choose_best_subjects_for_requirements(
    grades: dict[str, str], requirements: ParsedRequirement
) -> tuple[list[str], list[RequirementGroup]]:
    selected: list[str] = []
    unmet: list[RequirementGroup] = []
    normalized_grades = {normalize_subject_code(code): grade for code, grade in grades.items()}

    for group in requirements:
        valid = [
            alternative.code
            for alternative in group.alternatives
            if alternative.code in normalized_grades
            and alternative.code not in selected
            and grade_meets_minimum(normalized_grades[alternative.code], alternative.minimum_grade)
        ]
        if valid:
            valid.sort(key=lambda code: (-grade_points(normalized_grades[code]), code))
            selected.append(valid[0])
        else:
            unmet.append(group)

    return selected, unmet


def requirements_are_met(grades: dict[str, str], requirements: ParsedRequirement) -> bool:
    _selected, unmet = choose_best_subjects_for_requirements(grades, requirements)
    return not unmet
