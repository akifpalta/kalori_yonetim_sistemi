from django.urls import path

from apps.accounts.views import ProfileUpdateView, RegisterView, UserLoginView, UserLogoutView, UserPasswordChangeView, UserPasswordResetView

urlpatterns = [
    path("kayit/", RegisterView.as_view(), name="register"),
    path("giris/", UserLoginView.as_view(), name="login"),
    path("cikis/", UserLogoutView.as_view(), name="logout"),
    path("profil/", ProfileUpdateView.as_view(), name="profile"),
    path("sifre-degistir/", UserPasswordChangeView.as_view(), name="password_change"),
    path("sifre-sifirla/", UserPasswordResetView.as_view(), name="password_reset"),
]
