from django.contrib.auth.signals import user_logged_in
from django.contrib.auth.models import User
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from apps.streaks.services import touch_streak


@receiver(user_logged_in)
def update_login_streak(sender, request, user, **kwargs):
    touch_streak(user, "login")


@receiver(post_migrate)
def create_default_superuser(sender, **kwargs):
    if sender.name != "apps.accounts":
        return
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser(username="admin", email="admin@example.com", password="admin")
