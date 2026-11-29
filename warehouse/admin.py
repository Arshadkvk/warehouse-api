from django.contrib import admin

from .models import (
    Pallet,
    StorageLocation,
    Shuttle,
    WarehouseOperation,
    OccupancySnapshot,
)


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = (
        "pallet_number",
        "barcode",
        "product_name",
        "quantity",
        "loaded_at",
        "unloaded_at",
    )

    search_fields = (
        "pallet_number",
        "barcode",
        "product_name",
    )


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "row",
        "column",
        "is_transfer_point",
        "current_pallet",
    )

    list_filter = (
        "row",
        "column",
        "is_transfer_point",
    )


@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):
    list_display = (
        "identifier",
        "status",
        "battery_percentage",
    )


@admin.register(WarehouseOperation)
class WarehouseOperationAdmin(admin.ModelAdmin):
    list_display = (
        "operation_type",
        "pallet",
        "location",
        "performed_by",
        "created_at",
    )

    list_filter = ("operation_type",)


@admin.register(OccupancySnapshot)
class OccupancySnapshotAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "occupied_count",
        "free_count",
    )
