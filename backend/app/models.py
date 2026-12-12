from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class DietType(str, Enum):
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    EGGETARIAN = "eggetarian"
    HIGH_PROTEIN = "high-protein"
    LOW_CARB = "low-carb"
    CUSTOM = "custom"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very-active"


class Goal(str, Enum):
    LOSS = "loss"
    MAINTAIN = "maintain"
    GAIN = "gain"


class Profile(BaseModel):
    age: int = Field(25, ge=13, le=100)
    sex: str = "other"
    height_cm: float = Field(170, gt=50, le=250)
    weight_kg: float = Field(70, gt=20, le=300)
    activity: ActivityLevel = ActivityLevel.MODERATE
    goal: Goal = Goal.MAINTAIN
    diet: DietType = DietType.VEGAN
    allergies: list[str] = Field(default_factory=list)
    likes: list[str] = Field(default_factory=list)
    dislikes: list[str] = Field(default_factory=list)
    cuisines: list[str] = Field(default_factory=list)
    taste_preferences: list[str] = Field(default_factory=list)
    budget_per_meal: Optional[float] = Field(None, ge=0)
    max_cooking_minutes: Optional[int] = Field(None, ge=5, le=360)

    @field_validator("sex")
    @classmethod
    def validate_sex(cls, value: str) -> str:
        normalized = value.lower().strip()
        if normalized not in {"male", "female", "other"}:
            raise ValueError("sex must be male, female, or other")
        return normalized


class GenerateRequest(BaseModel):
    profile: Profile
    days: int = Field(1, ge=1, le=7)
    meal_slots: list[str] = Field(
        default_factory=lambda: [
            "breakfast",
            "morning-snack",
            "lunch",
            "evening-snack",
            "dinner",
            "midnight-snack",
        ]
    )
    weights: dict[str, float] = Field(
        default_factory=lambda: {
            "nutrition": 0.5,
            "preference": 0.3,
            "slot": 0.2,
        }
    )

    @field_validator("weights")
    @classmethod
    def validate_weights(cls, value: dict[str, float]) -> dict[str, float]:
        required = {"nutrition", "preference", "slot"}
        if set(value) != required:
            raise ValueError("weights must contain nutrition, preference, and slot")
        if any(weight < 0 for weight in value.values()):
            raise ValueError("weights cannot be negative")
        total = sum(value.values())
        if total <= 0:
            raise ValueError("weights must have a positive total")
        return {key: weight / total for key, weight in value.items()}
