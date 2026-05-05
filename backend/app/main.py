from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.academic import router as academic_router
from app.routes.assessment import router as assessment_router
from app.routes.basket import router as basket_router
from app.routes.guidance import router as guidance_router
from app.routes.programmes import router as programmes_router
from app.routes.subjects import router as subjects_router


app = FastAPI(
    title="Njia API",
    description="KUCCPS-style eligibility and guidance API for Kenyan KCSE students.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "njia-api"}


app.include_router(subjects_router)
app.include_router(academic_router)
app.include_router(programmes_router)
app.include_router(basket_router)
app.include_router(assessment_router)
app.include_router(guidance_router)
