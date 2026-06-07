from django.conf import settings
from django.db import models


class Streak(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="streak")
    current_count = models.PositiveIntegerField(default=0)
    longest_count = models.PositiveIntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}: {self.current_count} gün"


class StreakEvent(models.Model):
    EVENT_TYPES = [("login", "Giriş"), ("meal", "Öğün"), ("water_goal", "Su Hedefi")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="streak_events")
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "event_type", "date")
        ordering = ["-date", "-created_at"]
