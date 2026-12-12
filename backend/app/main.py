from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .data import MEALS
from .models import GenerateRequest
from .recommendation import COMMON_ALLERGIES, generate_plan


app = FastAPI(
    title="MealRec",
    description="Constraint-aware personalized meal recommendation prototype",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "MealRec"}


@app.get("/api/allergens")
def allergens():
    return {"allergens": sorted(COMMON_ALLERGIES)}


@app.get("/api/meals")
def meals():
    return {"count": len(MEALS), "meals": MEALS}


@app.post("/api/plan")
def create_plan(request: GenerateRequest):
    return generate_plan(
        MEALS,
        request.profile,
        request.days,
        request.meal_slots,
        request.weights,
    )


@app.get("/")
def index():
    return FileResponse(frontend_dir / "index.html")
