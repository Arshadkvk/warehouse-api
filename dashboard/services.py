from datetime import timedelta

from django.utils import timezone

from warehouse.models import OccupancySnapshot, StorageLocation, WarehouseOperation


def get_dashboard_data():
    locations = list(
        StorageLocation.objects.filter(is_transfer_point=False).select_related(
            "current_pallet"
        )
    )
    capacity = len(locations)
    inventory = []
    for location in locations:
        if not location.is_occupied:
            continue
        pallet = location.current_pallet
        inventory.append({
            "id": pallet.id,
            "location": location.code,
            "pallet_number": pallet.pallet_number,
            "barcode": pallet.barcode,
            "product_name": pallet.product_name,
            "quantity": pallet.quantity,
            "loaded_at": pallet.loaded_at,
        })

    occupied = len(inventory)
    return {
        "summary": {
            "capacity": capacity,
            "occupied": occupied,
            "free": capacity - occupied,
            "utilization_percentage": round(occupied / capacity * 100, 2) if capacity else 0,
            "total_quantity": sum(item["quantity"] for item in inventory),
        },
        "history": get_occupancy_history(capacity, occupied),
        "inventory": inventory,
        "recent_operations": get_recent_operations(),
    }


def get_occupancy_history(capacity, current_occupied):
    today = timezone.localdate()
    start_date = today - timedelta(days=6)
    snapshots = dict(
        OccupancySnapshot.objects.filter(date__range=(start_date, today)).values_list(
            "date", "occupied_count"
        )
    )
    previous_snapshot = (
        OccupancySnapshot.objects.filter(date__lt=start_date).order_by("-date").first()
    )
    last_occupied = previous_snapshot.occupied_count if previous_snapshot else None

    history = []
    for index in range(7):
        date = start_date + timedelta(days=index)
        if date == today:
            last_occupied = current_occupied
        elif date in snapshots:
            last_occupied = snapshots[date]

        history.append({
            "date": date.isoformat(),
            "occupied": last_occupied,
            "free": capacity - last_occupied if last_occupied is not None else None,
        })
    return history


def get_recent_operations():
    operations = WarehouseOperation.objects.select_related(
        "pallet", "location", "performed_by"
    )[:10]
    return [
        {
            "id": operation.id,
            "operation_type": operation.operation_type,
            "pallet_number": operation.pallet.pallet_number,
            "location": operation.location.code,
            "performed_by": operation.performed_by.username,
            "created_at": operation.created_at,
        }
        for operation in operations
    ]
