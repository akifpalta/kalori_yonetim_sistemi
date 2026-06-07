from django.urls import path

from apps.water.views import WaterCreateView, WaterView

urlpatterns = [
    path("", WaterView.as_view(), name="water"),
    path("ekle/", WaterCreateView.as_view(), name="water_add"),
]
