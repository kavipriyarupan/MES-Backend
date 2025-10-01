from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.shortcuts import get_object_or_404
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    ForgotPasswordSerializer,
    UserExistenceCheckSerializer,
)


def get_tokens_for_user(user):
    """Generate JWT tokens for a user."""
    refresh = RefreshToken.for_user(user)
    return {
        "authorization": str(refresh.access_token),
        "is_success": True,
        "login_details": {
            "user_id": user.user_id,
            "name": user.name,
            "role_id": user.role_id,
        },
    }


class RegisterView(generics.CreateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)

        return Response(
            {
                "message": "User created successfully",
                "user_id": response.data.get("user_id"),
            },
            status=status.HTTP_201_CREATED,
        )


class GetUsersView(generics.ListAPIView):
    queryset = CustomUser.objects.all()
    print(queryset)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]


class EditUserView(generics.UpdateAPIView):
    """Edit user details (user_id, name, role_id)."""

    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(CustomUser, user_id=self.kwargs["user_id"])


class DeleteUserView(generics.DestroyAPIView):
    """Delete a user by user_id."""

    queryset = CustomUser.objects.all()
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(CustomUser, user_id=self.kwargs["user_id"])

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]
        password = serializer.validated_data["password"]

        try:
            user = CustomUser.objects.get(user_id=user_id)
       
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
            )

        # ✅ Correct password check
        if not user.check_password(password):
            return Response(
                {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
            )

     

        # ✅ Generate JWT tokens
        tokens = get_tokens_for_user(user)

        return Response(tokens, status=status.HTTP_200_OK)


class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]

        try:
            CustomUser.objects.get(user_id=user_id)
            return Response(
                {"message": "User exists. You can now proceed with resetting the password."},
                status=status.HTTP_200_OK,
            )
        except CustomUser.DoesNotExist:
            return Response({"error": "User ID not found"}, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(generics.GenericAPIView):
    def post(self, request):
        user_id = request.data.get("user_id")
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not all([user_id, old_password, new_password]):
            return Response(
                {"error": "User ID, old password, and new password are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = CustomUser.objects.get(user_id=user_id)
        except CustomUser.DoesNotExist:
            return Response({"error": "User ID not found."}, status=status.HTTP_404_NOT_FOUND)

        if not check_password(old_password, user.password):
            return Response({"error": "Old password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)

        if check_password(new_password, user.password):
            return Response({"error": "New password cannot be the same as the old password."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            validate_password(new_password, user)
        except ValidationError as e:
            return Response({"error": list(e.messages)}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        return Response({"message": "Password changed successfully!"}, status=status.HTTP_200_OK)


class UserExistenceCheckView(generics.GenericAPIView):
    serializer_class = UserExistenceCheckSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = serializer.validated_data["user_id"]

        try:
            CustomUser.objects.get(user_id=user_id)
            return Response({"message": "User exists."}, status=status.HTTP_200_OK)
        except CustomUser.DoesNotExist:
            return Response({"error": "User ID not found."}, status=status.HTTP_404_NOT_FOUND)
        
