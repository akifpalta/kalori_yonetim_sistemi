from django.contrib import admin

from apps.accounts.models import DailyGoal, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "daily_calorie_need", "water_need_ml", "goal")
    search_fields = ("user__username", "full_name", "user__email")


@admin.register(DailyGoal)
class DailyGoalAdmin(admin.ModelAdmin):
    list_display = ("user", "calorie_goal", "protein_goal", "carb_goal", "fat_goal", "water_goal_ml")
