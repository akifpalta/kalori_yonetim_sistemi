from django.utils import timezone
from django.db.models import Sum

from apps.accounts.models import DailyGoal
from apps.badges.services import award_badge
from apps.meals.models import Meal
from apps.water.models import WaterIntake


def kullanici_rehberi(request):
    if not request.user.is_authenticated:
        return {}

    bugun = timezone.localdate()
    kayit_gunu = (bugun - timezone.localtime(request.user.date_joined).date()).days + 1
    ilk_uc_gun = 1 <= kayit_gunu <= 3
    bildirimler = []
    hedef, _ = DailyGoal.objects.get_or_create(user=request.user)
    bugunku_ogunler = Meal.objects.filter(user=request.user, date=bugun)
    bugunku_su = WaterIntake.objects.filter(user=request.user, date=bugun)
    tamamlanan_ogun_turleri = set(bugunku_ogunler.values_list("meal_type", flat=True))
    ogun_gorevi_tamam = len(tamamlanan_ogun_turleri) >= len(Meal.MEAL_TYPES)
    icilen_su = bugunku_su.aggregate(total=Sum("amount_ml"))["total"] or 0
    su_gorevi_tamam = bool(hedef.water_goal_ml and icilen_su >= hedef.water_goal_ml)
    gunluk_gorev_tamam = ogun_gorevi_tamam and su_gorevi_tamam

    profile = getattr(request.user, "profile", None)
    simdi = timezone.localtime().time()
    takip_basladi = not profile or simdi >= profile.wake_time

    if takip_basladi and not bugunku_ogunler.exists():
        bildirimler.append("Bugün henüz öğün girişi yapmadın. Serini korumak için ilk öğününü ekleyebilirsin.")
    if takip_basladi and not bugunku_su.exists():
        bildirimler.append("Bugün henüz su girişi yapmadın. Günlük su hedefin için ilk bardağı kaydet.")
    if gunluk_gorev_tamam:
        award_badge(request.user, "goal_completed")

    return {
        "ilk_uc_gun_rehberi_goster": ilk_uc_gun,
        "kayit_gunu": kayit_gunu,
        "kullanici_bildirimleri": bildirimler,
        "bugun_iso": bugun.isoformat(),
        "ogun_gorevi_tamam": ogun_gorevi_tamam,
        "su_gorevi_tamam": su_gorevi_tamam,
        "gunluk_gorev_tamam": gunluk_gorev_tamam,
    }
