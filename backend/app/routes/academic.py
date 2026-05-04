from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import AcademicProfileResponse, GradeInput
from app.services.api_facade import build_academic_profile


router = APIRouter(prefix="/api/academic", tags=["academic"])


@router.post("/profile", response_model=AcademicProfileResponse)
def academic_profile(payload: GradeInput) -> dict:
    try:
        return build_academic_profile(payload.grades)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
