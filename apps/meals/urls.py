from django.urls import path

from apps.meals.views import MealCreateView, MealDeleteView, MealListView, MealUpdateView

urlpatterns = [
    path("", MealListView.as_view(), name="meals"),
    path("ekle/", MealCreateView.as_view(), name="meal_create"),
    path("<int:pk>/duzenle/", MealUpdateView.as_view(), name="meal_update"),
    path("<int:pk>/sil/", MealDeleteView.as_view(), name="meal_delete"),
]
