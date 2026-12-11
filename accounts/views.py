from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from .tasks import send_otp_sms_task

from .models import User, PasswordResetOTP
from .serializers import LoginSerializer, RegisterSerializer, RequestPasswordResetSerializer, VerifyOTPAndResetPasswordSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = LoginSerializer.get_token(user)
        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_200_OK,
        )

class RequestPasswordResetView(generics.GenericAPIView):
    serializer_class = RequestPasswordResetSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data['phone']

        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            return Response({'detail':'کاربری با این شماره یافت نشد'}, status=404)

        otp_instance, created = PasswordResetOTP.objects.get_or_create(phone=phone, is_used=False)
        otp_code = otp_instance.generate_otp()

        send_otp_sms_task.delay(phone, otp_code)
        return Response({'detail': 'کد تایید ارسال شد'}, status=200)

class VerifyOTPAndResetPasswordView(generics.GenericAPIView):
    serializer_class = VerifyOTPAndResetPasswordSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone']
        otp_code = serializer.validated_data['otp_code']
        new_password = serializer.validated_data['new_password']

        try:
            otp_instance = PasswordResetOTP.objects.filter(
                phone=phone,
                otp_code=otp_code,
                is_used=False,
                created_at__gte=timezone.now() - timedelta(minutes=2)
            ).latest('created_at')

        except PasswordResetOTP.DoesNotExist:
            return Response({'detail':'کد تایید منقضی شده است'}, status=400)

        user = User.objects.get(phone=phone)
        user.set_password(new_password)
        user.save()
        otp_instance.is_used = True
        otp_instance.save()

        return Response({'detail':'رمز عبور با موفقیت تغییر کرد'}, status=200)



