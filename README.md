# MealRec

MealRec is an simple app that helps you choose meals that are right for you, ( This App is by Hari Kishan Tiwari, Student of M.Tech at BITS Pilani WILP )

## Features

- Profile-based calorie and macronutrient targets
- Vegetarian, vegan, eggetarian, high-protein, low-carb, and custom diet rules
- Common allergen filtering
- Conservative handling of incompatible items
- 1-day or 7-day meal-plan generation
- Configurable scoring weights
- Cuisine, taste, ingredient, budget, cooking-time, and variety preferences
- Responsive local web interface
- Email/password accounts with saved profiles and temporary guest mode
- FastAPI and pytest backend

## Accounts and guest mode

Create an account with an email address and a password of at least 12 characters to save your profile between visits. Meal plans are generated from the saved profile and your current preferences. Guest profiles remain in the browser session and are not written to the database.

Accounts, profiles, and hashed session tokens are stored in the local SQLite database at `backend/mealrec.db`. The app uses Argon2 password hashes and HttpOnly session cookies. The development server uses HTTP with non-secure cookies; deploy behind HTTPS and enable the Secure cookie flag before exposing the app publicly.

## Meal photos and attribution

The sample meals include locally stored illustrative photos. Each meal card links to the photo source and its Creative Commons license. Photos are visual references only; dietary and allergy decisions must use the meal's ingredient and allergen data.

## Prices

The sample USD prices were converted to INR at 1 USD = ₹92.42, using the Frankfurter/ECB reference rate dated 2026-12-11. Prices are rounded to the nearest rupee and are conversions of prototype values, not live Indian grocery prices. The rate source is linked in the generated plan.

## Run locally

```powershell
cd backend
& "C:\Program Files\Python311\python.exe" -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000

## Test

```powershell
cd backend
.\\.venv\\Scripts\\Activate.ps1
pytest -q
```
