from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import BasketRecommendRequest, BasketRecommendationResponse
from app.services.api_facade import recommend_basket


router = APIRouter(prefix="/api/basket", tags=["basket"])


@router.post("/recommend", response_model=BasketRecommendationResponse)
def basket_recommendation(payload: BasketRecommendRequest) -> dict:
    try:
        return recommend_basket(payload.grades, payload.programme_codes, mean_grade=payload.mean_grade)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
