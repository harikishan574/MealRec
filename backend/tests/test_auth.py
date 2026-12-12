import uuid


def _profile_payload():
    return {
        "age": 31,
        "sex": "female",
        "height_cm": 165,
        "weight_kg": 62,
        "activity": "light",
        "goal": "maintain",
        "diet": "vegetarian",
        "allergies": ["peanuts"],
        "likes": ["lentils"],
        "dislikes": [],
        "cuisines": ["Indian"],
        "taste_preferences": ["savory"],
        "budget_per_meal_inr": 180,
        "max_cooking_minutes": 30,
    }


def test_registration_session_profile_persistence_and_logout(client):
    email = f"mealrec-{uuid.uuid4().hex}@example.com"
    password = "StrongMealRecPassword123!"
    registration = client.post(
        "/api/auth/register",
        json={"email": email, "password": password},
    )

    assert registration.status_code == 201
    assert registration.json()["email"] == email
    cookie = registration.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert client.get("/api/auth/me").json()["authenticated"] is True

    saved = client.put("/api/profile", json=_profile_payload())
    assert saved.status_code == 200
    assert saved.json()["profile"]["budget_per_meal_inr"] == 180

    logout = client.post("/api/auth/logout")
    assert logout.status_code == 204
    assert client.get("/api/auth/me").json() == {"authenticated": False}

    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    session = client.get("/api/auth/me").json()
    assert session["profile"] == _profile_payload()


def test_registration_duplicate_and_invalid_password_are_rejected(client):
    email = f"mealrec-{uuid.uuid4().hex}@example.com"
    password = "StrongMealRecPassword123!"
    payload = {"email": email, "password": password}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    assert client.post("/api/auth/register", json=payload).status_code == 409

    client.post("/api/auth/logout")
    invalid_login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "WrongMealRecPassword123!"},
    )
    assert invalid_login.status_code == 401


def test_profile_requires_authenticated_session(client):
    response = client.put("/api/profile", json=_profile_payload())
    assert response.status_code == 401
