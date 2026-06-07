from decimal import Decimal

from apps.accounts.models import DailyGoal


ACTIVITY_FACTORS = {
    "sedentary": Decimal("1.20"),
    "light": Decimal("1.375"),
    "moderate": Decimal("1.55"),
    "active": Decimal("1.725"),
}

GOAL_ADJUSTMENTS = {
    "lose": Decimal("-400"),
    "maintain": Decimal("0"),
    "gain": Decimal("300"),
}


def calculate_nutrition(age, gender, height_cm, weight_kg, activity_level, goal):
    height = Decimal(str(height_cm))
    weight = Decimal(str(weight_kg))
    age = Decimal(str(age))
    base = (Decimal("10") * weight) + (Decimal("6.25") * height) - (Decimal("5") * age)
    bmr = base + (Decimal("5") if gender == "male" else Decimal("-161"))
    calories = max(Decimal("1200"), (bmr * ACTIVITY_FACTORS[activity_level]) + GOAL_ADJUSTMENTS[goal])
    protein = weight * (Decimal("2.0") if goal == "gain" else Decimal("1.6"))
    fat = (calories * Decimal("0.25")) / Decimal("9")
    carbs = (calories - (protein * Decimal("4")) - (fat * Decimal("9"))) / Decimal("4")
    water = int(weight * Decimal("35"))
    return {
        "bmr": round(bmr, 2),
        "daily_calorie_need": round(calories, 2),
        "protein_need": round(protein, 2),
        "carb_need": round(max(carbs, Decimal("0")), 2),
        "fat_need": round(fat, 2),
        "water_need_ml": water,
    }


def sync_profile_goals(profile):
    values = calculate_nutrition(
        profile.age,
        profile.gender,
        profile.height_cm,
        profile.weight_kg,
        profile.activity_level,
        profile.goal,
    )
    for field, value in values.items():
        setattr(profile, field, value)
    DailyGoal.objects.update_or_create(
        user=profile.user,
        defaults={
            "calorie_goal": values["daily_calorie_need"],
            "protein_goal": values["protein_need"],
            "carb_goal": values["carb_need"],
            "fat_goal": values["fat_need"],
            "water_goal_ml": values["water_need_ml"],
        },
    )
    return profile
