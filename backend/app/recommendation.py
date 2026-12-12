from typing import Iterable

from .data import PRICING_INFO
from .models import Profile


COMMON_ALLERGIES = {
    "milk",
    "egg",
    "fish",
    "shellfish",
    "nuts",
    "peanuts",
    "wheat",
    "soy",
}


def calculate_targets(profile: Profile) -> dict[str, float]:
    if profile.sex == "male":
        bmr = 10 * profile.weight_kg + 6.25 * profile.height_cm - 5 * profile.age + 5
    elif profile.sex == "female":
        bmr = 10 * profile.weight_kg + 6.25 * profile.height_cm - 5 * profile.age - 161
    else:
        bmr = 10 * profile.weight_kg + 6.25 * profile.height_cm - 5 * profile.age - 78

    activity_factor = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very-active": 1.9,
    }[profile.activity.value]
    calories = bmr * activity_factor

    if profile.goal.value == "loss":
        calories -= 300
    elif profile.goal.value == "gain":
        calories += 300

    return {
        "calories": round(max(calories, 1200)),
        "protein": round(profile.weight_kg * (1.6 if profile.goal.value == "gain" else 1.2), 1),
        "carbs": round(max(calories * 0.45 / 4, 50), 1),
        "fat": round(max(calories * 0.25 / 9, 20), 1),
    }


def _is_compatible(meal: dict, profile: Profile) -> tuple[bool, str | None]:
    if meal.get("ingredients_complete", True) is False:
        return False, "Ingredient or allergen data is incomplete"

    diet = profile.diet.value
    if diet != "custom" and diet not in meal["diet_tags"]:
        return False, f"Not suitable for {diet} diet"

    declared_allergens = {item.lower().strip() for item in profile.allergies}
    known_allergens = {item.lower().strip() for item in meal["allergens"]}
    conflicts = sorted(declared_allergens & known_allergens)
    if conflicts:
        return False, f"Contains declared allergen: {', '.join(conflicts)}"

    if profile.dislikes:
        disliked = {item.lower() for item in profile.dislikes}
        ingredients = {item.lower() for item in meal["ingredients"]}
        if disliked & ingredients:
            return False, "Contains a disliked ingredient"
    return True, None


def _preference_score(meal: dict, profile: Profile) -> float:
    score = 0.0
    if meal["cuisine"].lower() in {item.lower() for item in profile.cuisines}:
        score += 0.35
    if profile.likes:
        liked = {item.lower() for item in profile.likes}
        ingredients = {item.lower() for item in meal["ingredients"]}
        score += 0.35 * len(liked & ingredients) / len(liked)
    if profile.taste_preferences:
        tastes = {item.lower() for item in profile.taste_preferences}
        score += 0.30 * len(tastes & set(meal["taste"])) / len(tastes)
    if not profile.cuisines and not profile.likes and not profile.taste_preferences:
        return 0.5
    return min(score, 1.0)


def _nutrition_score(meal: dict, targets: dict[str, float], slot: str) -> float:
    slot_calories = {
        "breakfast": 0.25,
        "morning-snack": 0.10,
        "lunch": 0.35,
        "evening-snack": 0.10,
        "dinner": 0.25,
        "midnight-snack": 0.05,
    }.get(slot, 0.20)
    target = targets["calories"] * slot_calories
    calorie_error = abs(meal["calories"] - target) / max(target, 1)
    calorie_component = max(0.0, 1.0 - calorie_error)

    protein_target = targets["protein"] * slot_calories
    protein_error = abs(meal["protein"] - protein_target) / max(protein_target, 1)
    protein_component = max(0.0, 1.0 - protein_error)
    return 0.7 * calorie_component + 0.3 * protein_component


def generate_plan(
    meals: Iterable[dict],
    profile: Profile,
    days: int,
    meal_slots: list[str],
    weights: dict[str, float],
) -> dict:
    targets = calculate_targets(profile)
    warnings: list[str] = []
    compatible_meals = []
    for meal in meals:
        compatible, reason = _is_compatible(meal, profile)
        if compatible:
            compatible_meals.append(meal)
        elif reason:
            warnings.append(f"{meal['name']}: {reason}")

    plan = []
    used_ids: set[str] = set()
    for day_number in range(1, days + 1):
        day = {"day": day_number, "meals": []}
        for slot in meal_slots:
            candidates = [
                meal
                for meal in compatible_meals
                if slot in meal["slot"] and meal["id"] not in used_ids
            ]
            if not candidates:
                candidates = [
                    meal
                    for meal in compatible_meals
                    if slot in meal["slot"]
                ]

            if not candidates:
                continue

            ranked = []
            for meal in candidates:
                nutrition = _nutrition_score(meal, targets, slot)
                preference = _preference_score(meal, profile)
                slot_fit = 1.0
                cost_fit = 1.0
                if profile.budget_per_meal_inr is not None:
                    cost_fit = (
                        1.0
                        if meal["budget_inr"] <= profile.budget_per_meal_inr
                        else 0.25
                    )
                time_fit = 1.0
                if profile.max_cooking_minutes is not None:
                    time_fit = (
                        1.0
                        if meal["minutes"] <= profile.max_cooking_minutes
                        else 0.25
                    )
                score = (
                    weights["nutrition"] * nutrition
                    + weights["preference"] * preference
                    + weights["slot"] * slot_fit
                ) * cost_fit * time_fit
                ranked.append((score, meal))

            ranked.sort(key=lambda item: (-item[0], item[1]["name"]))
            score, selected = ranked[0]
            used_ids.add(selected["id"])
            day["meals"].append(
                {
                    "slot": slot,
                    "meal_id": selected["id"],
                    "name": selected["name"],
                    "cuisine": selected["cuisine"],
                    "calories": selected["calories"],
                    "protein": selected["protein"],
                    "carbs": selected["carbs"],
                    "fat": selected["fat"],
                    "minutes": selected["minutes"],
                    "budget_inr": selected["budget_inr"],
                    "score": round(score, 3),
                    "ingredients": selected["ingredients"],
                    "allergens": selected["allergens"],
                    "instructions": selected["instructions"],
                    "image": selected["image"],
                    "image_credit": selected["image_credit"],
                    "image_source": selected["image_source"],
                    "image_license": selected["image_license"],
                    "image_license_url": selected["image_license_url"],
                }
            )
        plan.append(day)

    requested_slots = days * len(meal_slots)
    covered_slots = sum(len(day["meals"]) for day in plan)
    return {
        "targets": targets,
        "pricing": PRICING_INFO,
        "plan": plan,
        "coverage": round(covered_slots / requested_slots, 3),
        "warnings": sorted(set(warnings)),
    }
