"""
URL configuration for kalori_yonetim_sistemi project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from apps.dashboard.views import (
    AdminDashboardView,
    AdminMealListView,
    AdminUserDeleteView,
    AdminUserListView,
    AdminUserUpdateView,
    AdminWaterListView,
    DashboardView,
)

schema_view = get_schema_view(
    openapi.Info(title="Kalori Yönetim API", default_version="v1", description="Flutter uyumlu Kalori ve Beslenme Takip Sistemi API"),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='login', permanent=False), name='home'),
    path('panel/', DashboardView.as_view(), name='dashboard'),
    path('', include('apps.accounts.urls')),
    path('ogunler/', include('apps.meals.urls')),
    path('su/', include('apps.water.urls')),
    path('raporlar/', include('apps.reports.urls')),
    path('yonetim/', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('yonetim/kullanicilar/', AdminUserListView.as_view(), name='admin_users'),
    path('yonetim/kullanicilar/<int:pk>/duzenle/', AdminUserUpdateView.as_view(), name='admin_user_update'),
    path('yonetim/kullanicilar/<int:pk>/sil/', AdminUserDeleteView.as_view(), name='admin_user_delete'),
    path('yonetim/ogun-kayitlari/', AdminMealListView.as_view(), name='admin_meals'),
    path('yonetim/su-kayitlari/', AdminWaterListView.as_view(), name='admin_water'),
    path('api/', include(('apps.api.urls', 'api'), namespace='v1')),
    path('api/v1/', include(('apps.api.urls', 'api'), namespace='api-v1')),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
]
