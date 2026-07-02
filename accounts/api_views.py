"""
accounts/api_views.py
JWT login and logout REST API views.
Login returns both access and refresh tokens.
Logout blacklists the refresh token to invalidate the session.
"""

from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import UserMaster


class LoginAPIView(APIView):
    """
    POST /api/v1/auth/login/
    Accepts {username, password}; returns JWT access + refresh tokens with user info.
    Uses generic error message to avoid leaking whether email or password is wrong.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")

        user = authenticate(username=username, password=password)
        if not user or not user.is_active:
            # Generic message – requirement 5.1
            return Response(
                {"detail": "Invalid credentials. Please try again."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Generate JWT token pair
        refresh = RefreshToken.for_user(user)

        # Attach role info to the response payload
        try:
            user_master = user.user_master
            role = user_master.role
            full_name = user_master.full_name
        except UserMaster.DoesNotExist:
            role = "Admin"
            full_name = user.get_full_name() or user.username

        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.pk,
                "username": user.username,
                "email": user.email,
                "full_name": full_name,
                "role": role,
            }
        }, status=status.HTTP_200_OK)


class LogoutAPIView(APIView):
    """
    POST /api/v1/auth/logout/
    Blacklists the refresh token so it cannot be reused.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "Logged out successfully."}, status=status.HTTP_200_OK)
        except TokenError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
