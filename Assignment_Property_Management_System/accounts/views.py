from django.contrib.auth import hashers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from accounts.models import User
from accounts.serializers import AppTokenObtainPairSerializer


class RegisterView(APIView):
    """POST /api/auth/register — create a new accounts.User."""

    permission_classes = [AllowAny]

    def post(self, request):
        username = (request.data.get("username") or "").strip()
        email = (request.data.get("email") or "").strip()
        password = request.data.get("password") or ""

        if not username or not password:
            return Response(
                {"error": "username and password are required."},
                status=400,
            )

        if User.objects.filter(username__iexact=username).exists():
            return Response({"error": "username already exists."}, status=400)

        if email and User.objects.filter(email__iexact=email).exists():
            return Response({"error": "email already exists."}, status=400)

        try:
            user = User.objects.create(
                username=username,
                email=email,
                password=hashers.make_password(password),
            )
            return Response(
                {
                    "message": "User created successfully.",
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                },
                status=201,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class LoginView(TokenObtainPairView):
    """POST /api/auth/login — return access + refresh tokens."""

    permission_classes = [AllowAny]
    serializer_class = AppTokenObtainPairSerializer
