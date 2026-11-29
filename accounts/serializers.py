from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "role",
            "is_active",
        ]
        read_only_fields = fields


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, min_length=8, max_length=128, trim_whitespace=False,
    )
    role = serializers.ChoiceField(choices=[User.Role.AUDITOR, User.Role.TECHNICIAN])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        candidate = User(username=attrs["username"], email=attrs.get("email", ""))
        try:
            validate_password(attrs["password"], user=candidate)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": exc.messages}) from exc
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UpdateUserSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(
        choices=[User.Role.AUDITOR, User.Role.TECHNICIAN], required=False,
    )

    class Meta:
        model = User
        fields = ["email", "role", "is_active"]


class ResetPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(
        write_only=True, min_length=8, max_length=128, trim_whitespace=False,
    )

    def validate_password(self, value):
        try:
            validate_password(value, user=self.context["target_user"])
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        return value
