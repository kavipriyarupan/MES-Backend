from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import CustomUser

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=6)

    class Meta:
        model = CustomUser
        fields = ['user_id', 'name', 'role_id', 'password', 'created_by']

    def create(self, validated_data):
        user = CustomUser(
            user_id=validated_data['user_id'],
            name=validated_data['name'],
            role_id=validated_data['role_id'],
            created_by=validated_data['created_by']
        )

        user.set_password(validated_data['password'])
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=255, required=True)
    password = serializers.CharField(write_only=True, required=True) 

    def validate_password(self, value):
    
        if len(value) < 6:
            raise serializers.ValidationError("Password must be at least 6 characters.")
        return value


class UserSerializer(serializers.ModelSerializer):

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = CustomUser
        fields = ['id', 'user_id', 'name', 'role_id', 'created_by', 'created_at', 'updated_at']
class UserExistenceCheckSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=255, required=True)

    def validate_user_id(self, value):
        """Verify if the user exists by user_id."""
        try:

            CustomUser.objects.get(user_id=value)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError("User ID not found.")
        return value
class ForgotPasswordSerializer(serializers.Serializer):
    user_id = serializers.CharField(max_length=255, required=True) 
    new_password = serializers.CharField(write_only=True, required=True, min_length=6) 
    
    def validate_user_id(self, value):
        """Verify if the user exists."""
        try:

            CustomUser.objects.get(user_id=value)
        except CustomUser.DoesNotExist:
            raise serializers.ValidationError("User ID not found.")
        return value

    def validate_new_password(self, value):
        """Validate the new password (check if it meets criteria)."""

        try:
            validate_password(value)
        except serializers.ValidationError as e:
            raise serializers.ValidationError(f"Password error: {e}")
        return value
    
    