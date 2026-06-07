from apps.badges.models import Badge, UserBadge


BADGE_SEED = {
    "first_login": ("İlk Giriş Rozeti", "Sisteme ilk girişini yaptın.", "✨"),
    "streak_7": ("7 Gün Seri Rozeti", "7 gün üst üste aktif kaldın.", "🔥"),
    "streak_30": ("30 Gün Seri Rozeti", "30 günlük disiplini tamamladın.", "🏆"),
    "streak_100": ("100 Gün Seri Rozeti", "100 günlük efsane seri.", "💎"),
    "water_champion": ("Su Şampiyonu Rozeti", "Günlük su hedefini tamamladın.", "💧"),
    "goal_completed": ("Hedef Tamamlandı Rozeti", "Günlük hedeflerini tamamladın.", "🎯"),
}


def ensure_badges():
    for code, (name, description, icon) in BADGE_SEED.items():
        Badge.objects.get_or_create(code=code, defaults={"name": name, "description": description, "icon": icon})


def award_badge(user, code):
    ensure_badges()
    badge = Badge.objects.get(code=code)
    user_badge, created = UserBadge.objects.get_or_create(user=user, badge=badge)
    return user_badge, created
