from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from apps.accounts.models import DailyGoal, UserProfile
from apps.accounts.services import sync_profile_goals
from apps.badges.models import Badge, UserBadge
from apps.meals.models import Meal
from apps.streaks.models import Streak, StreakEvent
from apps.water.models import WaterIntake


class UserProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email")
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = UserProfile
        fields = ["username", "email", "full_name", "age", "gender", "height_cm", "weight_kg", "target_weight_kg", "wake_time", "sleep_time", "activity_level", "goal", "bmr", "daily_calorie_need", "protein_need", "carb_need", "fat_need", "water_need_ml"]
        read_only_fields = ["bmr", "daily_calorie_need", "protein_need", "carb_need", "fat_need", "water_need_ml"]

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        if "email" in user_data:
            instance.user.email = user_data["email"]
            instance.user.save(update_fields=["email"])
        for key, value in validated_data.items():
            setattr(instance, key, value)
        sync_profile_goals(instance)
        instance.save()
        return instance


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=160)
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, validators=[validate_password])
    age = serializers.IntegerField(min_value=12, max_value=100)
    gender = serializers.ChoiceField(choices=UserProfile.GENDER_CHOICES)
    height_cm = serializers.DecimalField(max_digits=5, decimal_places=2)
    weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2)
    target_weight_kg = serializers.DecimalField(max_digits=5, decimal_places=2)
    wake_time = serializers.TimeField()
    sleep_time = serializers.TimeField()
    activity_level = serializers.ChoiceField(choices=UserProfile.ACTIVITY_CHOICES)
    goal = serializers.ChoiceField(choices=UserProfile.GOAL_CHOICES)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Bu kullanıcı adı zaten kullanılıyor.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Bu email adresi zaten kullaniliyor.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        profile_fields = {key: validated_data.pop(key) for key in ["full_name", "age", "gender", "height_cm", "weight_kg", "target_weight_kg", "wake_time", "sleep_time", "activity_level", "goal"]}
        user = User.objects.create_user(username=validated_data["username"], email=validated_data["email"], password=validated_data["password"])
        first, *rest = profile_fields["full_name"].split()
        user.first_name = first
        user.last_name = " ".join(rest)
        user.save()
        profile = UserProfile.objects.create(user=user, **profile_fields)
        sync_profile_goals(profile)
        profile.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Geçersiz kullanıcı bilgileri.")
        if not user.is_active:
            raise serializers.ValidationError("Kullanici hesabi pasif.")
        attrs["user"] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])


class MealSerializer(serializers.ModelSerializer):
    meal_type = serializers.ChoiceField(choices=Meal.MEAL_TYPES, default="snack")
    meal_type_display = serializers.CharField(source="get_meal_type_display", read_only=True)
    calories = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=0)
    protein = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=0, required=False)
    carbs = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=0, required=False)
    fat = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=0, required=False)

    class Meta:
        model = Meal
        fields = ["id", "meal_type", "meal_type_display", "food_name", "calories", "protein", "carbs", "fat", "date", "created_at"]
        read_only_fields = ["date", "created_at"]


class WaterIntakeSerializer(serializers.ModelSerializer):
    amount_ml = serializers.IntegerField(min_value=1, max_value=10000)

    class Meta:
        model = WaterIntake
        fields = ["id", "amount_ml", "date", "created_at"]
        read_only_fields = ["date", "created_at"]


class UserSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "full_name"]

    def get_full_name(self, user):
        profile = getattr(user, "profile", None)
        if profile and profile.full_name:
            return profile.full_name
        return user.get_full_name()


class DailyGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyGoal
        fields = ["calorie_goal", "protein_goal", "carb_goal", "fat_goal", "water_goal_ml"]


class StreakSerializer(serializers.ModelSerializer):
    class Meta:
        model = Streak
        fields = ["current_count", "longest_count", "last_activity_date"]


class StreakEventSerializer(serializers.ModelSerializer):
    event_type_display = serializers.CharField(source="get_event_type_display", read_only=True)

    class Meta:
        model = StreakEvent
        fields = ["event_type", "event_type_display", "date", "created_at"]


class BadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Badge
        fields = ["code", "name", "description", "icon"]


class UserBadgeSerializer(serializers.ModelSerializer):
    badge = BadgeSerializer()

    class Meta:
        model = UserBadge
        fields = ["badge", "earned_at"]


class AdminUserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "is_active", "is_staff", "is_superuser", "date_joined", "last_login", "role", "profile"]

    def get_role(self, user):
        if user.is_superuser:
            return "Super Admin"
        if user.is_staff:
            return "Admin"
        return "Kullanıcı"


class AdminUserManageSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(required=False, allow_blank=True, write_only=True)
    age = serializers.IntegerField(required=False, min_value=12, max_value=100, write_only=True)
    height_cm = serializers.DecimalField(required=False, max_digits=5, decimal_places=2, write_only=True)
    weight_kg = serializers.DecimalField(required=False, max_digits=5, decimal_places=2, write_only=True)
    target_weight_kg = serializers.DecimalField(required=False, max_digits=5, decimal_places=2, write_only=True)
    daily_calorie_need = serializers.DecimalField(required=False, max_digits=8, decimal_places=2, write_only=True)
    new_password = serializers.CharField(required=False, write_only=True, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "full_name",
            "age",
            "height_cm",
            "weight_kg",
            "target_weight_kg",
            "daily_calorie_need",
            "new_password",
        ]
        read_only_fields = ["id"]

    def update(self, instance, validated_data):
        profile_data = {}
        for field in ["full_name", "age", "height_cm", "weight_kg", "target_weight_kg", "daily_calorie_need"]:
            if field in validated_data:
                profile_data[field] = validated_data.pop(field)
        password = validated_data.pop("new_password", "")
        for key, value in validated_data.items():
            setattr(instance, key, value)
        if password:
            instance.set_password(password)
        instance.save()

        profile = getattr(instance, "profile", None)
        if profile:
            for key, value in profile_data.items():
                setattr(profile, key, value)
            sync_profile_goals(profile)
            if "daily_calorie_need" in profile_data and hasattr(instance, "daily_goal"):
                instance.daily_goal.calorie_goal = profile.daily_calorie_need
                instance.daily_goal.save(update_fields=["calorie_goal", "updated_at"])
            profile.save()
        return instance
