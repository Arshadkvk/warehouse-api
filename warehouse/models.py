from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Pallet(models.Model):
    pallet_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    loaded_at = models.DateTimeField(default=timezone.now)
    unloaded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0),
                name="pallet_quantity_positive",
            ),
        ]

    def __str__(self):
        return self.pallet_number


class StorageLocation(models.Model):
    class Column(models.TextChoices):
        A = "A", "A"
        B = "B", "B"
        C = "C", "C"
        D = "D", "D"
        E = "E", "E"

    code = models.CharField(max_length=2, unique=True)
    row = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    column = models.CharField(max_length=1, choices=Column.choices)
    is_transfer_point = models.BooleanField(default=False)
    current_pallet = models.OneToOneField(
        Pallet,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="storage_location",
    )

    @property
    def is_occupied(self):
        return self.current_pallet_id is not None

    class Meta:
        ordering = ["row", "column"]
        constraints = [
            models.UniqueConstraint(
                fields=["row", "column"],
                name="unique_warehouse_coordinate",
            ),
            models.CheckConstraint(
                condition=models.Q(row__range=(1, 5)),
                name="valid_warehouse_row",
            ),
            models.CheckConstraint(
                condition=models.Q(column__in=["A", "B", "C", "D", "E"]),
                name="valid_warehouse_column",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        code="A1",
                        row=1,
                        column="A",
                        is_transfer_point=True,
                        current_pallet__isnull=True,
                    )
                    | (
                        ~models.Q(code="A1")
                        & ~models.Q(row=1, column="A")
                        & models.Q(is_transfer_point=False)
                    )
                ),
                name="valid_transfer_point",
            ),
        ]

    def __str__(self):
        return self.code


class Shuttle(models.Model):
    class Status(models.TextChoices):
        IDLE = "IDLE", "Idle"
        BUSY = "BUSY", "Busy"
        OFFLINE = "OFFLINE", "Offline"

    identifier = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IDLE)
    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(battery_percentage__range=(0, 100)),
                name="valid_shuttle_battery",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["IDLE", "BUSY", "OFFLINE"]),
                name="valid_shuttle_status",
            ),
        ]

    def __str__(self):
        return self.identifier


class WarehouseOperation(models.Model):
    class OperationType(models.TextChoices):
        LOAD = "LOAD", "Load"
        UNLOAD = "UNLOAD", "Unload"

    operation_type = models.CharField(max_length=10, choices=OperationType.choices)
    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="operations",
    )
    location = models.ForeignKey(
        StorageLocation,
        on_delete=models.PROTECT,
        related_name="operations",
    )
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="warehouse_operations",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.operation_type} - {self.pallet.pallet_number} - {self.location.code}"


class OccupancySnapshot(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(24)],
    )

    @property
    def free_count(self):
        return 24 - self.occupied_count

    class Meta:
        ordering = ["date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(occupied_count__range=(0, 24)),
                name="valid_occupancy_count",
            ),
        ]

    def __str__(self):
        return f"{self.date} - {self.occupied_count}/24"
