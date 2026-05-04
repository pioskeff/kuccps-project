from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class GradeInput(BaseModel):
    grades: dict[str, str] = Field(..., description="KCSE subject code or alias mapped to grade")


class SubjectResponse(BaseModel):
    code: str
    name: str
    group: str
    aliases: list[str]


class BestSubjectResponse(BaseModel):
    code: str
    grade: str
    points: int


class AcademicProfileResponse(BaseModel):
    aggregate_points: int
    mean_grade_band: str
    best_7_subjects: list[BestSubjectResponse]


class RequirementAlternativeResponse(BaseModel):
    code: str
    name: str
    minimum_grade: str


class RequirementGroupResponse(BaseModel):
    alternatives: list[RequirementAlternativeResponse]


class ProgrammeSummaryResponse(BaseModel):
    programme_code: str
    institution_name: str
    programme_name: str
    level: Literal["degree", "diploma"]
    category: str | None = None
    cutoff_2023: float | None = None
    cutoff_2022: float | None = None
    requirements: list[RequirementGroupResponse] = Field(default_factory=list)
    source_page: int | None = None
    confidence: str


class ProgrammeEligibilityResponse(ProgrammeSummaryResponse):
    status: str
    reasons: list[str]
    cluster_score: float | None = None
    raw_cluster_points: int | None = None
    aggregate_points: int | None = None
    subjects_used: list[str] = Field(default_factory=list)


class EligibleProgrammesRequest(GradeInput):
    level: Literal["degree", "diploma", "all"] = "degree"
    limit: int = Field(50, ge=1, le=500)
    include_not_eligible: bool = False
    mean_grade: str | None = None
    query: str | None = None


class EligibleProgrammesResponse(BaseModel):
    academic_profile: AcademicProfileResponse
    results: list[ProgrammeEligibilityResponse]
    total_considered: int
    total_returned: int
