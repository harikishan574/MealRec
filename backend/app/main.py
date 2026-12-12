from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .data import MEALS
from .database import (
    SESSION_MAX_AGE_SECONDS,
    EmailAlreadyRegistered,
    create_account,
    create_session,
    delete_session,
    get_account_by_email,
    get_profile,
    get_user_for_session,
    initialize_database,
    save_profile,
)
from .models import AuthCredentials, GenerateRequest, Profile
from .recommendation import COMMON_ALLERGIES, generate_plan


SESSION_COOKIE_NAME = "mealrec_session"
PASSWORD_HASHER = PasswordHasher()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(
    title="MealRec",
    description="Constraint-aware personalized meal recommendation prototype",
    version="0.1.0",
    lifespan=lifespan,
)

frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        secure=False,
        path="/",
    )


def require_user(request: Request) -> dict:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    user = get_user_for_session(token) if token else None
    if user is None:
        raise HTTPException(status_code=401, detail="Please log in to continue")
    return user


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "MealRec"}


@app.post("/api/auth/register", status_code=201)
def register(credentials: AuthCredentials, response: Response):
    email = str(credentials.email).lower()
    password_hash = PASSWORD_HASHER.hash(credentials.password)
    try:
        user_id, token = create_account(email, password_hash)
    except EmailAlreadyRegistered:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists",
        ) from None

    set_session_cookie(response, token)
    return {"email": email, "profile": get_profile(user_id)}


@app.post("/api/auth/login")
def login(credentials: AuthCredentials, response: Response):
    email = str(credentials.email).lower()
    user = get_account_by_email(email)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    try:
        PASSWORD_HASHER.verify(user["password_hash"], credentials.password)
    except VerifyMismatchError:
        raise HTTPException(status_code=401, detail="Invalid email or password") from None

    token = create_session(user["id"])
    set_session_cookie(response, token)
    return {"email": user["email"], "profile": get_profile(user["id"])}


@app.get("/api/auth/me")
def session_status(request: Request):
    token = request.cookies.get(SESSION_COOKIE_NAME)
    user = get_user_for_session(token) if token else None
    if user is None:
        return {"authenticated": False}
    return {
        "authenticated": True,
        "email": user["email"],
        "profile": get_profile(user["id"]),
    }


@app.post("/api/auth/logout", status_code=204)
def logout(request: Request):
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if token:
        delete_session(token)
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE_NAME, path="/", samesite="lax")
    return response


@app.put("/api/profile")
def update_profile(profile: Profile, user: dict = Depends(require_user)):
    return {"profile": save_profile(user["id"], profile)}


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
