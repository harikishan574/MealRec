from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_generate_plan_api():
    response = client.post(
        "/api/plan",
        json={
            "profile": {
                "age": 25,
                "sex": "other",
                "height_cm": 170,
                "weight_kg": 70,
                "activity": "moderate",
                "goal": "maintain",
                "diet": "vegan",
                "allergies": [],
                "likes": ["lentil"],
                "dislikes": [],
                "cuisines": ["Indian"],
                "taste_preferences": ["spiced"],
            },
            "days": 1,
            "meal_slots": ["breakfast", "lunch", "dinner"],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["coverage"] == 1.0
    assert len(body["targets"]) == 4
