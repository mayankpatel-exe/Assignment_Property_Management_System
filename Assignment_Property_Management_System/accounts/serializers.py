from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.db.models import Q
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from accounts.models import User as AppUser

AuthUser = get_user_model()


class AppTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Authenticate against accounts.User (username or email), then issue JWT."""

    def validate(self, attrs):
        raw_username = attrs.get("username") or ""
        raw_password = attrs.get("password") or ""
        username = raw_username.strip()
        password = raw_password.strip()

        if not username or not password:
            raise serializers.ValidationError(
                "username and password are required.",
            )

        app_user = (
            AppUser.objects.filter(Q(username__iexact=username) | Q(email__iexact=username))
            .first()
        )

        if app_user is None:
            raise serializers.ValidationError(
                f"No accounts.User found for '{username}'. "
                "Register first with POST /api/auth/register/.",
            )

        if not check_password(password, app_user.password):
            raise serializers.ValidationError(
                "Password does not match for this user. "
                "Use the exact password from registration.",
            )

        auth_user, _ = AuthUser.objects.get_or_create(
            username=app_user.username,
            defaults={"email": app_user.email or ""},
        )
        auth_user.set_password(password)
        if app_user.email and auth_user.email != app_user.email:
            auth_user.email = app_user.email
        auth_user.is_active = True
        auth_user.save()

        refresh = self.get_token(auth_user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }
