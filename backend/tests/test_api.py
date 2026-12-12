def test_generate_plan_api(client):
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
    assert body["pricing"]["currency"] == "INR"
    assert body["pricing"]["usd_to_inr_rate"] == 92.42
    assert body["plan"][0]["meals"][0]["image"].startswith("/static/meals/")
    assert "budget_inr" in body["plan"][0]["meals"][0]


def test_generate_plan_api_accepts_30_days(client):
    response = client.post(
        "/api/plan",
        json={
            "profile": {"diet": "vegan"},
            "days": 30,
            "meal_slots": ["breakfast"],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["plan"]) == 30
    assert body["plan"][0]["day"] == 1
    assert body["plan"][-1]["day"] == 30


def test_generate_plan_api_rejects_more_than_30_days(client):
    response = client.post(
        "/api/plan",
        json={
            "profile": {"diet": "vegan"},
            "days": 31,
            "meal_slots": ["breakfast"],
        },
    )

    assert response.status_code == 422
