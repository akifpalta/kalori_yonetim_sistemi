from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.api import views

app_name = "api"

urlpatterns = [
    path("register", views.register, name="register_short"),
    path("register/", views.register, name="register_root"),
    path("login", views.login, name="login_short"),
    path("login/", views.login, name="login_root"),
    path("dashboard", views.dashboard, name="dashboard_short"),
    path("auth/register/", views.register, name="register"),
    path("auth/login/", views.login, name="login"),
    path("auth/logout/", views.logout_view, name="logout"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/change-password/", views.change_password, name="change_password"),
    path("auth/forgot-password/", views.forgot_password, name="forgot_password"),
    path("profile/", views.profile, name="profile"),
    path("profile/update/", views.profile_update, name="profile_update"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("calorie-summary/", views.calorie_summary, name="calorie_summary"),
    path("macros/", views.macros, name="macros"),
    path("food/add", views.FoodAdd.as_view(), name="food_add_short"),
    path("food/add/", views.FoodAdd.as_view(), name="food_add"),
    path("meals/", views.MealListCreate.as_view(), name="meals"),
    path("meals/create/", views.MealListCreate.as_view(), name="meal_create"),
    path("meals/update/<int:pk>/", views.MealDetail.as_view(), name="meal_update"),
    path("meals/delete/<int:pk>/", views.MealDetail.as_view(), name="meal_delete"),
    path("water/add", views.WaterAdd.as_view(), name="water_add_short"),
    path("water/", views.WaterListCreate.as_view(), name="water"),
    path("water/add/", views.WaterAdd.as_view(), name="water_add"),
    path("streak/", views.streak, name="streak"),
    path("streak/history/", views.streak_history, name="streak_history"),
    path("badges/", views.badges, name="badges"),
    path("user-badges/", views.user_badges, name="user_badges"),
    path("reports/", views.report, {"period": "daily"}, name="reports"),
    path("reports/daily/", views.report, {"period": "daily"}, name="reports_daily"),
    path("reports/weekly/", views.report, {"period": "weekly"}, name="reports_weekly"),
    path("reports/monthly/", views.report, {"period": "monthly"}, name="reports_monthly"),
    path("reports/pdf/", views.report_pdf, name="reports_pdf"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin/users/", views.AdminUserList.as_view(), name="admin_users"),
    path("admin/users/<int:pk>/", views.AdminUserDetail.as_view(), name="admin_user_detail"),
    path("admin/statistics/", views.admin_statistics, name="admin_statistics"),
    path("admin/reports/", views.admin_reports, name="admin_reports"),
]
