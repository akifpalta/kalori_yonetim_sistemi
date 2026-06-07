from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from apps.meals.models import Meal
from apps.water.models import WaterIntake


def date_window(period, start=None, end=None):
    today = timezone.localdate()
    if start and end:
        return start, end
    if period == "weekly":
        return today - timedelta(days=6), today
    if period == "monthly":
        return today.replace(day=1), today
    return today, today


def summarize(user, period="daily", start=None, end=None, meal_type=""):
    start, end = date_window(period, start, end)
    meals = Meal.objects.filter(user=user, date__range=(start, end))
    if meal_type:
        meals = meals.filter(meal_type=meal_type)
    water = WaterIntake.objects.filter(user=user, date__range=(start, end))
    totals = meals.aggregate(
        calories=Sum("calories"),
        protein=Sum("protein"),
        carbs=Sum("carbs"),
        fat=Sum("fat"),
    )
    water_total = water.aggregate(total=Sum("amount_ml"))["total"] or 0
    by_day = []
    cursor = start
    while cursor <= end:
        day_meals = meals.filter(date=cursor)
        day_water = water.filter(date=cursor)
        by_day.append({
            "date": cursor.isoformat(),
            "calories": float(day_meals.aggregate(total=Sum("calories"))["total"] or 0),
            "protein": float(day_meals.aggregate(total=Sum("protein"))["total"] or 0),
            "carbs": float(day_meals.aggregate(total=Sum("carbs"))["total"] or 0),
            "fat": float(day_meals.aggregate(total=Sum("fat"))["total"] or 0),
            "water": day_water.aggregate(total=Sum("amount_ml"))["total"] or 0,
        })
        cursor += timedelta(days=1)
    return {
        "start": start,
        "end": end,
        "totals": {key: float(value or 0) for key, value in totals.items()},
        "water_total": water_total,
        "by_day": by_day,
    }
