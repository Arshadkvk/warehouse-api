from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrTechnician

from .models import Pallet, Shuttle, StorageLocation
from .serializers import (
    LoadPalletSerializer,
    PalletSerializer,
    ShuttleSerializer,
    StorageLocationSerializer,
    UnloadPalletSerializer,
)
from .services import load_pallet, unload_pallet


class WarehouseLocationsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        locations = list(StorageLocation.objects.select_related("current_pallet"))
        storage_locations = [
            location for location in locations if not location.is_transfer_point
        ]
        occupied = sum(location.is_occupied for location in storage_locations)
        capacity = len(storage_locations)
        serializer = StorageLocationSerializer(locations, many=True)
        return Response({
            "capacity": capacity,
            "occupied": occupied,
            "free": capacity - occupied,
            "locations": serializer.data,
        })


class LocationDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, code):
        location = get_object_or_404(
            StorageLocation.objects.select_related("current_pallet"),
            code=code,
        )
        return Response(StorageLocationSerializer(location).data)


class PalletListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pallets = Pallet.objects.filter(storage_location__isnull=False).order_by(
            "-loaded_at"
        )
        return Response(PalletSerializer(pallets, many=True).data)


class LoadPalletAPIView(APIView):
    permission_classes = [IsAdminOrTechnician]

    def post(self, request):
        serializer = LoadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location = load_pallet(user=request.user, data=serializer.validated_data)
        return Response(
            {
                "message": "Pallet loaded successfully.",
                "location": StorageLocationSerializer(location).data,
            },
            status=status.HTTP_201_CREATED,
        )


class UnloadPalletAPIView(APIView):
    permission_classes = [IsAdminOrTechnician]

    def post(self, request):
        serializer = UnloadPalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        location = unload_pallet(user=request.user, data=serializer.validated_data)
        return Response({
            "message": "Pallet unloaded successfully.",
            "location": StorageLocationSerializer(location).data,
        })


class ShuttleStatusAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttle = get_object_or_404(Shuttle, identifier="SH-001")
        return Response(ShuttleSerializer(shuttle).data)


class ShuttleListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        shuttles = Shuttle.objects.order_by("identifier")
        return Response(ShuttleSerializer(shuttles, many=True).data)
