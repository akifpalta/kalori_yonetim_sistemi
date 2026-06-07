from django.conf import settings
from django.db import models


class Badge(models.Model):
    CODES = [
        ("first_login", "İlk Giriş Rozeti"),
        ("streak_7", "7 Gün Seri Rozeti"),
        ("streak_30", "30 Gün Seri Rozeti"),
        ("streak_100", "100 Gün Seri Rozeti"),
        ("water_champion", "Su Şampiyonu Rozeti"),
        ("goal_completed", "Hedef Tamamlandı Rozeti"),
    ]

    code = models.CharField(max_length=40, choices=CODES, unique=True)
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=12, default="★")

    def __str__(self):
        return self.name


class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_badges")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="users")
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "badge")
        ordering = ["-earned_at"]

    def __str__(self):
        return f"{self.user.username} - {self.badge.name}"
