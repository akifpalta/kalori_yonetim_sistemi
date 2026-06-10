from datetime import datetime

from django.contrib.auth import logout
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.http import HttpResponse
from django.utils import timezone
from reportlab.pdfgen import canvas
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import DailyGoal
from apps.api.responses import api_response
from apps.api.serializers import (
    AdminUserSerializer,
    AdminUserManageSerializer,
    BadgeSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    MealSerializer,
    RegisterSerializer,
    StreakEventSerializer,
    StreakSerializer,
    UserBadgeSerializer,
    UserProfileSerializer,
    UserSummarySerializer,
    WaterIntakeSerializer,
)
from apps.badges.models import Badge, UserBadge
from apps.badges.services import award_badge, ensure_badges
from apps.dashboard.services import dashboard_context
from apps.meals.models import Meal
from apps.reports.services import summarize
from apps.streaks.models import StreakEvent
from apps.streaks.services import current_streak, touch_streak
from apps.water.models import WaterIntake


def token_payload(user):
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


def auth_payload(user):
    return {"user": UserSummarySerializer(user).data, "tokens": token_payload(user)}


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return api_response(auth_payload(user), "Kayit basarili.", status.HTTP_201_CREATED)
    return api_response(errors=serializer.errors, message="Kayit basarisiz.", status_code=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data["user"]
        touch_streak(user, "login")
        return api_response(auth_payload(user), "Giris basarili.")
    return api_response(errors=serializer.errors, message="Giris basarisiz.", status_code=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def logout_view(request):
    refresh = request.data.get("refresh")
    if refresh:
        RefreshToken(refresh).blacklist()
    logout(request)
    return api_response(message="Çıkış yapıldı.")


@api_view(["POST"])
def change_password(request):
    serializer = ChangePasswordSerializer(data=request.data)
    if serializer.is_valid():
        if not request.user.check_password(serializer.validated_data["old_password"]):
            return api_response(errors={"old_password": ["Mevcut şifre hatalı."]}, message="Şifre değiştirilemedi.", status_code=400)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return api_response(message="Şifre güncellendi.")
    return api_response(errors=serializer.errors, message="Şifre değiştirilemedi.", status_code=400)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def forgot_password(request):
    form = PasswordResetForm(request.data)
    if form.is_valid():
        form.save(request=request, use_https=request.is_secure(), from_email="noreply@kalori.local")
        return api_response(message="Şifre sıfırlama bağlantısı email olarak gönderildi.")
    return api_response(errors=form.errors, message="İşlem başarısız.", status_code=400)


@api_view(["GET"])
def profile(request):
    return api_response(UserProfileSerializer(request.user.profile).data)


@api_view(["PUT", "PATCH"])
def profile_update(request):
    serializer = UserProfileSerializer(request.user.profile, data=request.data, partial=request.method == "PATCH")
    if serializer.is_valid():
        serializer.save()
        return api_response(serializer.data, "Profil güncellendi.")
    return api_response(errors=serializer.errors, message="Profil güncellenemedi.", status_code=400)


@api_view(["GET"])
def dashboard(request):
    context = dashboard_context(request.user)
    calorie_goal = float(context["goal"].calorie_goal or 0)
    water_goal = context["goal"].water_goal_ml
    streak_data = StreakSerializer(context["streak"]).data
    return api_response({
        "calories": {
            "goal": calorie_goal,
            "total": context["totals"]["calories"],
            "remaining": context["remaining_calories"],
            "percent": min(round((context["totals"]["calories"] / calorie_goal) * 100), 100) if calorie_goal else 0,
        },
        "water": {
            "goal_ml": water_goal,
            "total_ml": context["water_total"],
            "remaining_ml": context["water_remaining"],
            "percent": context["water_percent"],
        },
        "streak": streak_data,
        "goals": {
            "calories": calorie_goal,
            "protein": float(context["goal"].protein_goal or 0),
            "carbs": float(context["goal"].carb_goal or 0),
            "fat": float(context["goal"].fat_goal or 0),
            "water": water_goal,
        },
        "totals": context["totals"],
        "remaining_calories": context["remaining_calories"],
        "water_total": context["water_total"],
        "water_remaining": context["water_remaining"],
        "water_percent": context["water_percent"],
        "recent_meals": MealSerializer(context["recent_meals"], many=True).data,
    })


@api_view(["GET"])
def calorie_summary(request):
    return api_response(summarize(request.user, "daily"))


@api_view(["GET"])
def macros(request):
    context = dashboard_context(request.user)
    return api_response({"protein": context["totals"]["protein"], "carbs": context["totals"]["carbs"], "fat": context["totals"]["fat"]})


class MealListCreate(generics.ListCreateAPIView):
    serializer_class = MealSerializer

    def get_queryset(self):
        return Meal.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return api_response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return api_response(serializer.data, "Öğün oluşturuldu.", status.HTTP_201_CREATED)
        return api_response(errors=serializer.errors, message="Öğün oluşturulamadı.", status_code=400)

    def perform_create(self, serializer):
        create_meal(serializer, self.request.user)


def create_meal(serializer, user):
    kayit_zamani = timezone.now()
    meal = serializer.save(user=user, date=timezone.localdate(kayit_zamani))
    touch_streak(user, "meal", meal.date)
    return meal


class FoodAdd(APIView):
    def post(self, request, *args, **kwargs):
        serializer = MealSerializer(data=request.data)
        if serializer.is_valid():
            create_meal(serializer, request.user)
            return api_response(serializer.data, "Food added.", status.HTTP_201_CREATED)
        return api_response(errors=serializer.errors, message="Food could not be added.", status_code=status.HTTP_400_BAD_REQUEST)


class MealDetail(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = MealSerializer

    def get_queryset(self):
        return Meal.objects.filter(user=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        return api_response(self.get_serializer(self.get_object()).data)

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object(), data=request.data, partial=kwargs.pop("partial", False))
        if serializer.is_valid():
            serializer.save()
            return api_response(serializer.data, "Öğün güncellendi.")
        return api_response(errors=serializer.errors, message="Öğün güncellenemedi.", status_code=400)

    def destroy(self, request, *args, **kwargs):
        self.get_object().delete()
        return api_response(message="Öğün silindi.")


class WaterListCreate(generics.ListCreateAPIView):
    serializer_class = WaterIntakeSerializer

    def get_queryset(self):
        return WaterIntake.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return api_response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            self.perform_create(serializer)
            return api_response(serializer.data, "Su kaydı oluşturuldu.", status.HTTP_201_CREATED)
        return api_response(errors=serializer.errors, message="Su kaydı oluşturulamadı.", status_code=400)

    def perform_create(self, serializer):
        create_water_intake(serializer, self.request.user)


def create_water_intake(serializer, user):
    kayit_zamani = timezone.now()
    water = serializer.save(user=user, date=timezone.localdate(kayit_zamani))
    goal, _ = DailyGoal.objects.get_or_create(user=user)
    total = WaterIntake.objects.filter(user=user, date=water.date).aggregate(total=Sum("amount_ml"))["total"] or 0
    if goal.water_goal_ml and total >= goal.water_goal_ml:
        touch_streak(user, "water_goal", water.date)
        award_badge(user, "water_champion")
    return water


class WaterAdd(APIView):
    def post(self, request, *args, **kwargs):
        serializer = WaterIntakeSerializer(data=request.data)
        if serializer.is_valid():
            create_water_intake(serializer, request.user)
            return api_response(serializer.data, "Water added.", status.HTTP_201_CREATED)
        return api_response(errors=serializer.errors, message="Water could not be added.", status_code=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
def streak(request):
    return api_response(StreakSerializer(current_streak(request.user)).data)


@api_view(["GET"])
def streak_history(request):
    return api_response(StreakEventSerializer(StreakEvent.objects.filter(user=request.user)[:60], many=True).data)


@api_view(["GET"])
def badges(request):
    ensure_badges()
    return api_response(BadgeSerializer(Badge.objects.all(), many=True).data)


@api_view(["GET"])
def user_badges(request):
    return api_response(UserBadgeSerializer(UserBadge.objects.filter(user=request.user), many=True).data)


def parse_filters(request):
    start = request.query_params.get("start")
    end = request.query_params.get("end")
    parse = lambda value: datetime.strptime(value, "%Y-%m-%d").date() if value else None
    return parse(start), parse(end), request.query_params.get("meal_type", "")


@api_view(["GET"])
def report(request, period):
    start, end, meal_type = parse_filters(request)
    return api_response(summarize(request.user, period, start, end, meal_type))


@api_view(["GET"])
def report_pdf(request):
    data = summarize(request.user, request.query_params.get("period", "daily"))
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="kalori-raporu.pdf"'
    pdf = canvas.Canvas(response)
    pdf.setTitle("Kalori Raporu")
    pdf.drawString(72, 800, "Kalori ve Beslenme Raporu")
    pdf.drawString(72, 775, f"Tarih: {data['start']} - {data['end']}")
    y = 745
    for label, value in data["totals"].items():
        pdf.drawString(72, y, f"{label.title()}: {value}")
        y -= 22
    pdf.drawString(72, y, f"Su: {data['water_total']} ml")
    pdf.showPage()
    pdf.save()
    return response


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and (request.user.is_staff or request.user.is_superuser)


@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_dashboard(request):
    today = timezone.localdate()
    active_users = User.objects.annotate(
        activity_count=Count("meals", distinct=True) + Count("water_intakes", distinct=True)
    ).order_by("-activity_count", "username")[:8]
    return api_response({
        "total_users": User.objects.count(),
        "daily_active_users": StreakEvent.objects.filter(date=today).values("user").distinct().count(),
        "total_meals": Meal.objects.count(),
        "total_water": WaterIntake.objects.count(),
        "total_calories": float(Meal.objects.aggregate(total=Sum("calories"))["total"] or 0),
        "recent_users": AdminUserSerializer(User.objects.order_by("-date_joined")[:8], many=True).data,
        "active_users": AdminUserSerializer(active_users, many=True).data,
    })


class AdminUserList(generics.ListAPIView):
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdmin]
    queryset = User.objects.all().order_by("-date_joined")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        query = request.query_params.get("q", "").strip()
        if query:
            queryset = queryset.filter(username__icontains=query) | queryset.filter(email__icontains=query) | queryset.filter(first_name__icontains=query) | queryset.filter(last_name__icontains=query)
        serializer = self.get_serializer(queryset.distinct(), many=True)
        return api_response(serializer.data)


class AdminUserDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]
    queryset = User.objects.select_related("profile").all()

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return AdminUserManageSerializer
        return AdminUserSerializer

    def retrieve(self, request, *args, **kwargs):
        return api_response(AdminUserSerializer(self.get_object()).data)

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object(), data=request.data, partial=kwargs.pop("partial", False))
        if serializer.is_valid():
            user = serializer.save()
            return api_response(AdminUserSerializer(user).data, "Kullanıcı güncellendi.")
        return api_response(errors=serializer.errors, message="Kullanıcı güncellenemedi.", status_code=400)

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user == request.user:
            return api_response(errors={"user": ["Kendi hesabını silemezsin."]}, message="Kullanıcı silinemedi.", status_code=400)
        user.delete()
        return api_response(message="Kullanıcı silindi.")


@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_statistics(request):
    return admin_dashboard(request)


@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_reports(request):
    return api_response({
        "users": User.objects.count(),
        "meals": Meal.objects.count(),
        "water_records": WaterIntake.objects.count(),
        "badges": UserBadge.objects.count(),
    })
