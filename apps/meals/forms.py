from django import forms

from apps.meals.models import Meal


class MealForm(forms.ModelForm):
    class Meta:
        model = Meal
        fields = ["meal_type", "food_name", "calories", "protein", "carbs", "fat"]
        labels = {
            "meal_type": "Öğün Türü",
            "food_name": "Öğün Adı",
            "calories": "Kalori",
            "protein": "Protein",
            "carbs": "Karbonhidrat",
            "fat": "Yağ",
        }
        widgets = {
            "food_name": forms.TextInput(attrs={"placeholder": "Öğün adı"}),
            "calories": forms.NumberInput(attrs={"placeholder": "Kalori", "class": "clear-zero", "min": "0", "step": "0.01"}),
            "protein": forms.NumberInput(attrs={"placeholder": "Protein (g)", "class": "clear-zero", "min": "0", "step": "0.01"}),
            "carbs": forms.NumberInput(attrs={"placeholder": "Karbonhidrat (g)", "class": "clear-zero", "min": "0", "step": "0.01"}),
            "fat": forms.NumberInput(attrs={"placeholder": "Yağ (g)", "class": "clear-zero", "min": "0", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            for field in ["calories", "protein", "carbs", "fat"]:
                self.fields[field].initial = None
