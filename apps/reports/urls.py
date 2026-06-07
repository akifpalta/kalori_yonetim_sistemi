from django.urls import path

from apps.reports.views import ReportsView

urlpatterns = [path("", ReportsView.as_view(), name="reports")]
