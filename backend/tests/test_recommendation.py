from pathlib import Path

from app.data import MEALS, PRICING_INFO
from app.models import Profile
from app.recommendation import generate_plan


def test_health_endpoint(client):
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


def test_generated_meals_include_recipe_details():
    profile = Profile(diet="vegan")
    result = generate_plan(
        MEALS,
        profile,
        days=1,
        meal_slots=["lunch"],
        weights={"nutrition": 0.5, "preference": 0.3, "slot": 0.2},
    )
    selected = result["plan"][0]["meals"][0]
    source = next(item for item in MEALS if item["id"] == selected["meal_id"])

    assert selected["ingredients"] == source["ingredients"]
    assert selected["allergens"] == source["allergens"]
    assert selected["instructions"] == source["instructions"]
    assert selected["instructions"]


def test_every_meal_has_a_working_local_image_and_attribution(client):
    for meal in MEALS:
        assert meal["image_credit"]
        assert meal["image_source"].startswith("https://")
        assert meal["image_license"]
        assert meal["image_license_url"].startswith("https://")

        image_path = Path(__file__).resolve().parents[2] / "frontend" / meal["image"].removeprefix("/static/")
        assert image_path.is_file()
        assert client.get(meal["image"]).status_code == 200


def test_sample_prices_match_the_reference_usd_to_inr_conversion():
    original_prices_usd = {
        "ml-001": 1.2,
        "ml-002": 2.5,
        "ml-003": 2.8,
        "ml-004": 1.5,
        "ml-005": 2.0,
        "ml-006": 1.1,
        "ml-007": 2.2,
        "ml-008": 3.8,
        "ml-009": 1.8,
        "ml-010": 1.3,
    }

    for meal in MEALS:
        expected_price = round(
            original_prices_usd[meal["id"]] * PRICING_INFO["usd_to_inr_rate"]
        )
        assert meal["budget_inr"] == expected_price
