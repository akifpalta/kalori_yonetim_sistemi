from django import forms
from django.contrib.auth.models import User

from apps.accounts.models import UserProfile
from apps.accounts.services import sync_profile_goals


class AdminUserManagementForm(forms.ModelForm):
    full_name = forms.CharField(label="Ad Soyad", max_length=160, required=False)
    age = forms.IntegerField(label="Yaş", min_value=12, max_value=100, required=False)
    height_cm = forms.DecimalField(label="Boy", min_value=80, max_value=240, required=False)
    weight_kg = forms.DecimalField(label="Kilo", min_value=30, max_value=300, required=False)
    target_weight_kg = forms.DecimalField(label="Hedef Kilo", min_value=30, max_value=300, required=False)
    daily_calorie_need = forms.DecimalField(label="Günlük Kalori Hedefi", min_value=0, required=False)
    new_password = forms.CharField(label="Yeni Şifre Ata", widget=forms.PasswordInput, required=False)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "is_active", "is_staff", "is_superuser"]
        labels = {
            "username": "Kullanıcı Adı",
            "email": "E-posta",
            "first_name": "Ad",
            "last_name": "Soyad",
            "is_active": "Aktif",
            "is_staff": "Staff",
            "is_superuser": "Superuser",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = getattr(self.instance, "profile", None)
        if profile:
            self.fields["full_name"].initial = profile.full_name
            self.fields["age"].initial = profile.age
            self.fields["height_cm"].initial = profile.height_cm
            self.fields["weight_kg"].initial = profile.weight_kg
            self.fields["target_weight_kg"].initial = profile.target_weight_kg
            self.fields["daily_calorie_need"].initial = profile.daily_calorie_need
        self.fields["new_password"].help_text = "Boş bırakırsan şifre değişmez. Girilen şifre Django tarafından güvenli biçimde şifrelenir."

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("new_password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
            profile = getattr(user, "profile", None)
            if profile:
                profile.full_name = self.cleaned_data.get("full_name") or profile.full_name
                profile.age = self.cleaned_data.get("age") or profile.age
                profile.height_cm = self.cleaned_data.get("height_cm") or profile.height_cm
                profile.weight_kg = self.cleaned_data.get("weight_kg") or profile.weight_kg
                profile.target_weight_kg = self.cleaned_data.get("target_weight_kg") or profile.target_weight_kg
                sync_profile_goals(profile)
                if self.cleaned_data.get("daily_calorie_need") is not None:
                    profile.daily_calorie_need = self.cleaned_data["daily_calorie_need"]
                    if hasattr(user, "daily_goal"):
                        user.daily_goal.calorie_goal = profile.daily_calorie_need
                        user.daily_goal.save(update_fields=["calorie_goal", "updated_at"])
                profile.save()
        return user
