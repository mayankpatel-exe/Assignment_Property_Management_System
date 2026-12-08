from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.db.models import Q
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from accounts.models import User as AppUser

AuthUser = get_user_model()

class AppTokenObtainPairSerializer(TokenObtainPairSerializer):
    # login using accounts.User username or email

    def validate(self, attrs):
        username = (attrs.get('username') or '').strip()
        password = (attrs.get('password') or '').strip()

        if not username or not password:
            raise serializers.ValidationError('username and password are required.')

        # find user by username or email
        app_user = AppUser.objects.filter(Q(username=username) | Q(email=username)).first()

        if app_user is None:
            raise serializers.ValidationError('No active account found with the given credentials')

        if not check_password(password, app_user.password):
            raise serializers.ValidationError('No active account found with the given credentials')

        # keep django auth user in sync for jwt
        auth_user, created = AuthUser.objects.get_or_create(
            username=app_user.username,
            defaults={'email': app_user.email or ''},
        )
        auth_user.set_password(password)
        if app_user.email:
            auth_user.email = app_user.email
        auth_user.is_active = True
        auth_user.save()

        refresh = self.get_token(auth_user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
