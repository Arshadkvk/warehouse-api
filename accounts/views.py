from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .permissions import IsAdmin
from .serializers import (
    CreateUserSerializer,
    ResetPasswordSerializer,
    UpdateUserSerializer,
    UserSerializer,
)


class CurrentUserAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UserListCreateAPIView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        users = User.objects.order_by("id")
        return Response(UserSerializer(users, many=True).data)

    def post(self, request):
        serializer = CreateUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                user = serializer.save()
        except IntegrityError as exc:
            raise ValidationError({"username": "Username already exists."}) from exc
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailAPIView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        return Response(UserSerializer(user).data)

    @transaction.atomic
    def patch(self, request, pk):
        user = get_object_or_404(User.objects.select_for_update(), pk=pk)
        if user.pk == request.user.pk:
            raise PermissionDenied(
                "You cannot modify your own account through this endpoint."
            )
        if user.role == User.Role.ADMIN:
            raise PermissionDenied(
                "Admin accounts cannot be modified through this endpoint."
            )

        serializer = UpdateUserSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(user).data)


class ResetUserPasswordAPIView(APIView):
    permission_classes = [IsAdmin]

    @transaction.atomic
    def post(self, request, pk):
        user = get_object_or_404(User.objects.select_for_update(), pk=pk)
        if user.role == User.Role.ADMIN:
            raise PermissionDenied(
                "Admin passwords cannot be reset through this endpoint."
            )

        serializer = ResetPasswordSerializer(
            data=request.data, context={"target_user": user},
        )
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data["password"])
        user.save(update_fields=["password"])
        return Response({"message": "Password reset successfully."})
