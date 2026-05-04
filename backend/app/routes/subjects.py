from __future__ import annotations

from fastapi import APIRouter

from app.models.schemas import SubjectResponse
from app.services.api_facade import get_subject_catalog


router = APIRouter(prefix="/api/subjects", tags=["subjects"])


@router.get("", response_model=list[SubjectResponse])
def list_subjects() -> list[dict]:
    return get_subject_catalog()
