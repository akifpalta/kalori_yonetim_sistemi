import random

from django.db.models import Sum
from django.utils import timezone

from apps.accounts.models import DailyGoal
from apps.meals.models import Meal
from apps.streaks.services import current_streak
from apps.water.models import WaterIntake


MOTIVATIONAL_QUOTES = [
    "Bugünün küçük adımı, yarının güçlü alışkanlığıdır.",
    "İstikrar, motivasyonun sessiz kahramanıdır.",
    "Kendine verdiğin söz, en değerli hedeftir.",
    "Az ama düzenli ilerlemek, hiç durmamaktan iyidir.",
    "Bugün kendine iyi bakmak için güzel bir gün.",
    "Her doğru seçim, seni hedefine biraz daha yaklaştırır.",
    "Ritmini koru; sonuçlar peşinden gelir.",
    "Sağlıklı rutin, küçük zaferlerle büyür.",
]


def daily_motivation(user, date):
    seed = f"{date.isoformat()}:{user.pk or user.username}"
    return random.Random(seed).choice(MOTIVATIONAL_QUOTES)


def dashboard_context(user):
    today = timezone.localdate()
    goal, _ = DailyGoal.objects.get_or_create(user=user)
    meals = Meal.objects.filter(user=user, date=today)
    water = WaterIntake.objects.filter(user=user, date=today)
    totals = meals.aggregate(calories=Sum("calories"), protein=Sum("protein"), carbs=Sum("carbs"), fat=Sum("fat"))
    totals = {key: float(value or 0) for key, value in totals.items()}
    water_total = water.aggregate(total=Sum("amount_ml"))["total"] or 0
    calorie_goal = float(goal.calorie_goal or 0)
    water_goal = goal.water_goal_ml or 0
    return {
        "goal": goal,
        "totals": totals,
        "remaining_calories": max(calorie_goal - totals["calories"], 0),
        "water_total": water_total,
        "water_remaining": max(water_goal - water_total, 0),
        "water_percent": min(round((water_total / water_goal) * 100), 100) if water_goal else 0,
        "streak": current_streak(user),
        "daily_motivation": daily_motivation(user, today),
        "recent_meals": Meal.objects.filter(user=user)[:6],
    }
