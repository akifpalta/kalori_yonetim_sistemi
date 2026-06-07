from datetime import timedelta

from django.utils import timezone

from apps.badges.services import award_badge
from apps.streaks.models import Streak, StreakEvent


def touch_streak(user, event_type="login", date=None):
    date = date or timezone.localdate()
    streak, _ = Streak.objects.get_or_create(user=user)
    StreakEvent.objects.get_or_create(user=user, event_type=event_type, date=date)

    if streak.last_activity_date == date:
        pass
    elif streak.last_activity_date == date - timedelta(days=1):
        streak.current_count += 1
    else:
        streak.current_count = 1
    streak.last_activity_date = date
    streak.longest_count = max(streak.longest_count, streak.current_count)
    streak.save()

    if event_type == "login":
        award_badge(user, "first_login")
    for threshold, code in [(7, "streak_7"), (30, "streak_30"), (100, "streak_100")]:
        if streak.current_count >= threshold:
            award_badge(user, code)
    return streak


def current_streak(user):
    streak, _ = Streak.objects.get_or_create(user=user)
    today = timezone.localdate()
    if streak.last_activity_date and streak.last_activity_date < today - timedelta(days=1):
        streak.current_count = 0
        streak.save(update_fields=["current_count", "updated_at"])
    return streak
