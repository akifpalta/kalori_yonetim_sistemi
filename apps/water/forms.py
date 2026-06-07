from django import forms

from apps.water.models import WaterIntake


class WaterIntakeForm(forms.ModelForm):
    class Meta:
        model = WaterIntake
        fields = ["amount_ml"]
        labels = {"amount_ml": "İçilen Su Miktarı (ml)"}
