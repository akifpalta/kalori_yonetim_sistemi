from django.contrib import admin

from apps.meals.models import Meal


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ("user", "food_name", "meal_type", "calories", "date", "created_at")
    list_filter = ("meal_type", "date")
    search_fields = ("food_name", "user__username")
    readonly_fields = ("user", "meal_type", "food_name", "calories", "protein", "carbs", "fat", "date", "created_at", "updated_at")

    def has_add_permission(self, request):
        return False
