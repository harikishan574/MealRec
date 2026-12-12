# MealRec

MealRec is an M.Tech(BITS-Pilani WILP) dissertation prototype for a constraint-aware personalized healthy meal recommendation system.

## Features

- Profile-based calorie and macronutrient targets
- Vegetarian, vegan, eggetarian, high-protein, low-carb, and custom diet rules
- Common allergen filtering
- Conservative handling of incompatible items
- 1-day or 7-day meal-plan generation
- Configurable scoring weights
- Cuisine, taste, ingredient, budget, cooking-time, and variety preferences
- Responsive local web interface
- FastAPI and pytest backend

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
