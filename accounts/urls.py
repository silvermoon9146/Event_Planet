from django.urls import path

from .views import LoginView, LogoutView, RegisterView, RequestPasswordResetView, VerifyOTPAndResetPasswordView

app_name = "accounts"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("api/auth/password_reset/request", RequestPasswordResetView.as_view(), name="request-password-reset"),
    path("api/auth/password_reset/verify", VerifyOTPAndResetPasswordView.as_view(), name="verify-otp-reset-password"),
]
