from django.core.management.base import BaseCommand
from django.db import transaction

from warehouse.models import Shuttle, StorageLocation


class Command(BaseCommand):
    help = "Initialize warehouse locations and shuttle"

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0

        for row in range(1, 6):
            for column in "ABCDE":
                code = f"{column}{row}"
                _, created = StorageLocation.objects.get_or_create(
                    code=code,
                    defaults={
                        "row": row,
                        "column": column,
                        "is_transfer_point": code == "A1",
                    },
                )
                if created:
                    created_count += 1

        Shuttle.objects.get_or_create(
            identifier="SH-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 85,
            },
        )

        self.stdout.write(self.style.SUCCESS(f"Created {created_count} locations."))
        self.stdout.write(self.style.SUCCESS("Warehouse initialization completed."))
