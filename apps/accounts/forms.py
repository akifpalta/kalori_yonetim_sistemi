from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from apps.accounts.models import UserProfile
from apps.accounts.services import sync_profile_goals


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(label="Ad Soyad", max_length=160)
    email = forms.EmailField(label="E-posta")
    age = forms.IntegerField(label="Yaş", min_value=12, max_value=100)
    gender = forms.ChoiceField(label="Cinsiyet", choices=UserProfile.GENDER_CHOICES)
    height_cm = forms.DecimalField(label="Boy", min_value=80, max_value=240)
    weight_kg = forms.DecimalField(label="Kilo", min_value=30, max_value=300)
    target_weight_kg = forms.DecimalField(label="Hedef Kilo", min_value=30, max_value=300)
    wake_time = forms.TimeField(label="Uyanma Saati", widget=forms.TimeInput(attrs={"type": "time"}))
    sleep_time = forms.TimeField(label="Uyuma Saati", widget=forms.TimeInput(attrs={"type": "time"}))
    activity_level = forms.ChoiceField(label="Aktivite Durumu", choices=UserProfile.ACTIVITY_CHOICES)
    goal = forms.ChoiceField(label="Amaç", choices=UserProfile.GOAL_CHOICES)

    class Meta:
        model = User
        fields = ["full_name", "username", "email", "password1", "password2", "age", "gender", "height_cm", "weight_kg", "target_weight_kg", "wake_time", "sleep_time", "activity_level", "goal"]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        first, *rest = self.cleaned_data["full_name"].split()
        user.first_name = first
        user.last_name = " ".join(rest)
        if commit:
            user.save()
            profile = UserProfile.objects.create(
                user=user,
                full_name=self.cleaned_data["full_name"],
                age=self.cleaned_data["age"],
                gender=self.cleaned_data["gender"],
                height_cm=self.cleaned_data["height_cm"],
                weight_kg=self.cleaned_data["weight_kg"],
                target_weight_kg=self.cleaned_data["target_weight_kg"],
                wake_time=self.cleaned_data["wake_time"],
                sleep_time=self.cleaned_data["sleep_time"],
                activity_level=self.cleaned_data["activity_level"],
                goal=self.cleaned_data["goal"],
            )
            sync_profile_goals(profile)
            profile.save()
        return user


class ProfileForm(forms.ModelForm):
    email = forms.EmailField(label="E-posta")

    class Meta:
        model = UserProfile
        fields = ["full_name", "email", "age", "gender", "height_cm", "weight_kg", "target_weight_kg", "wake_time", "sleep_time", "activity_level", "goal"]
        labels = {
            "full_name": "Ad Soyad",
            "age": "Yaş",
            "gender": "Cinsiyet",
            "height_cm": "Boy",
            "weight_kg": "Kilo",
            "target_weight_kg": "Hedef Kilo",
            "wake_time": "Uyanma Saati",
            "sleep_time": "Uyuma Saati",
            "activity_level": "Aktivite Durumu",
            "goal": "Amaç",
        }
        widgets = {
            "wake_time": forms.TimeInput(attrs={"type": "time"}),
            "sleep_time": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        profile.user.email = self.cleaned_data["email"]
        first, *rest = self.cleaned_data["full_name"].split()
        profile.user.first_name = first
        profile.user.last_name = " ".join(rest)
        sync_profile_goals(profile)
        if commit:
            profile.user.save()
            profile.save()
        return profile
