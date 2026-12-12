from fastapi.testclient import TestClient

from app.data import MEALS
from app.main import app
from app.models import Profile
from app.recommendation import generate_plan


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_allergen_is_never_selected():
    profile = Profile(diet="vegan", allergies=["milk", "wheat", "soy"])
    result = generate_plan(
        MEALS,
        profile,
        days=7,
        meal_slots=["breakfast", "lunch", "dinner"],
        weights={"nutrition": 0.5, "preference": 0.3, "slot": 0.2},
    )
    selected = [
        meal["name"]
        for day in result["plan"]
        for meal in day["meals"]
    ]
    forbidden = {
        meal["name"]
        for meal in MEALS
        if set(meal["allergens"]) & {"milk", "wheat", "soy"}
    }
    assert forbidden.isdisjoint(selected)


def test_vegan_items_exclude_nonvegan_meals():
    profile = Profile(diet="vegan")
    result = generate_plan(
        MEALS,
        profile,
        days=1,
        meal_slots=["lunch"],
        weights={"nutrition": 0.5, "preference": 0.3, "slot": 0.2},
    )
    assert result["coverage"] == 1
    for day in result["plan"]:
        for meal in day["meals"]:
            source = next(item for item in MEALS if item["id"] == meal["meal_id"])
            assert "vegan" in source["diet_tags"]
