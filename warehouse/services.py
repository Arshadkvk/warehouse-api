from django.db import IntegrityError, OperationalError, connection, transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from .exceptions import WarehouseConflict, WarehouseUnavailable
from .models import OccupancySnapshot, Pallet, Shuttle, StorageLocation, WarehouseOperation


def get_storage_location(code):
    if code == "A1":
        raise ValidationError("A1 cannot be used for storage.")

    try:
        return StorageLocation.objects.get(code=code, is_transfer_point=False)
    except StorageLocation.DoesNotExist as exc:
        raise NotFound(f"Location {code} was not found.") from exc


def lock_warehouse():
    try:
        return Shuttle.objects.select_for_update().get(identifier="SH-001")
    except Shuttle.DoesNotExist as exc:
        raise WarehouseUnavailable("Warehouse has not been initialized.") from exc


def update_occupancy_snapshot():
    occupied_count = StorageLocation.objects.filter(
        is_transfer_point=False,
        current_pallet__isnull=False,
    ).count()
    OccupancySnapshot.objects.update_or_create(
        date=timezone.localdate(),
        defaults={"occupied_count": occupied_count},
    )


def load_pallet(*, user, data):
    try:
        with transaction.atomic():
            lock_warehouse()
            location = get_storage_location(data["destination"])
            if location.current_pallet_id is not None:
                raise WarehouseConflict(f"Location {location.code} is already occupied.")

            if Pallet.objects.filter(pallet_number=data["pallet_number"]).exists():
                raise WarehouseConflict("Pallet number already exists.")
            if Pallet.objects.filter(barcode=data["barcode"]).exists():
                raise WarehouseConflict("Barcode already exists.")

            pallet = Pallet.objects.create(
                pallet_number=data["pallet_number"],
                barcode=data["barcode"],
                product_name=data["product_name"],
                quantity=data["quantity"],
            )
            updated = StorageLocation.objects.filter(
                pk=location.pk,
                is_transfer_point=False,
                current_pallet__isnull=True,
            ).update(current_pallet=pallet)
            if updated != 1:
                raise WarehouseConflict("The destination is no longer available.")

            WarehouseOperation.objects.create(
                operation_type=WarehouseOperation.OperationType.LOAD,
                pallet=pallet,
                location=location,
                performed_by=user,
            )
            update_occupancy_snapshot()
            location.refresh_from_db()
            return location
    except IntegrityError as exc:
        raise WarehouseConflict(
            "The operation conflicts with existing warehouse data."
        ) from exc
    except OperationalError as exc:
        if connection.vendor == "sqlite" and "locked" in str(exc).lower():
            raise WarehouseUnavailable() from exc
        raise


def unload_pallet(*, user, data):
    try:
        with transaction.atomic():
            lock_warehouse()
            location = get_storage_location(data["location"])
            if location.current_pallet_id is None:
                raise WarehouseConflict(f"Location {location.code} is empty.")
            if location.current_pallet_id != data["pallet_id"]:
                raise WarehouseConflict(
                    "The pallet at this location has changed. "
                    "Refresh the warehouse and try again."
                )

            pallet = location.current_pallet
            updated = StorageLocation.objects.filter(
                pk=location.pk,
                current_pallet_id=pallet.pk,
                is_transfer_point=False,
            ).update(current_pallet=None)
            if updated != 1:
                raise WarehouseConflict("The warehouse state has changed.")

            pallet.unloaded_at = timezone.now()
            pallet.save(update_fields=["unloaded_at"])
            WarehouseOperation.objects.create(
                operation_type=WarehouseOperation.OperationType.UNLOAD,
                pallet=pallet,
                location=location,
                performed_by=user,
            )
            update_occupancy_snapshot()
            location.refresh_from_db()
            return location
    except IntegrityError as exc:
        raise WarehouseConflict(
            "The unload operation conflicts with existing warehouse data."
        ) from exc
    except OperationalError as exc:
        if connection.vendor == "sqlite" and "locked" in str(exc).lower():
            raise WarehouseUnavailable() from exc
        raise
