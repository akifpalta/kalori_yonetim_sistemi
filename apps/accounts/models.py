from decimal import Decimal

from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    GENDER_CHOICES = [("male", "Erkek"), ("female", "Kadın")]
    ACTIVITY_CHOICES = [
        ("sedentary", "Hareketsiz"),
        ("light", "Az Aktif"),
        ("moderate", "Orta Aktif"),
        ("active", "Çok Aktif"),
    ]
    GOAL_CHOICES = [
        ("lose", "Kilo Vermek"),
        ("maintain", "Kilo Korumak"),
        ("gain", "Kas Kazanmak"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=160)
    age = models.PositiveSmallIntegerField(default=18)
    gender = models.CharField(max_length=12, choices=GENDER_CHOICES)
    height_cm = models.DecimalField(max_digits=5, decimal_places=2)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    target_weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    wake_time = models.TimeField(default="08:00")
    sleep_time = models.TimeField(default="23:00")
    activity_level = models.CharField(max_length=20, choices=ACTIVITY_CHOICES)
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES)
    bmr = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    daily_calorie_need = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    protein_need = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    carb_need = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fat_need = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    water_need_ml = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name or self.user.username


class DailyGoal(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_goal")
    calorie_goal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    protein_goal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    carb_goal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    fat_goal = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    water_goal_ml = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def progress_defaults(self):
        return {
            "calorie_goal": Decimal(self.calorie_goal),
            "protein_goal": Decimal(self.protein_goal),
            "carb_goal": Decimal(self.carb_goal),
            "fat_goal": Decimal(self.fat_goal),
            "water_goal_ml": self.water_goal_ml,
        }

    def __str__(self):
        return f"{self.user.username} günlük hedefleri"
