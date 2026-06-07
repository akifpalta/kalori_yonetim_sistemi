from django.contrib import admin

from apps.water.models import WaterIntake


@admin.register(WaterIntake)
class WaterIntakeAdmin(admin.ModelAdmin):
    list_display = ("user", "amount_ml", "date", "created_at")
    list_filter = ("date",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("user", "amount_ml", "date", "created_at")

    def has_add_permission(self, request):
        return False
