from django.urls import path

from .views import (
    LoadPalletAPIView,
    LocationDetailAPIView,
    PalletListAPIView,
    ShuttleListAPIView,
    ShuttleStatusAPIView,
    UnloadPalletAPIView,
    WarehouseLocationsAPIView,
)

urlpatterns = [
    path("locations/", WarehouseLocationsAPIView.as_view(), name="warehouse-locations"),
    path("locations/<str:code>/", LocationDetailAPIView.as_view(), name="location-detail"),
    path("pallets/", PalletListAPIView.as_view(), name="pallet-list"),
    path("load/", LoadPalletAPIView.as_view(), name="load-pallet"),
    path("unload/", UnloadPalletAPIView.as_view(), name="unload-pallet"),
    path("shuttle/", ShuttleStatusAPIView.as_view(), name="shuttle-status"),
    path("shuttles/", ShuttleListAPIView.as_view(), name="shuttle-list"),
]
