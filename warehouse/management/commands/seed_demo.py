import os
from datetime import timedelta

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from warehouse.models import (
    OccupancySnapshot,
    Pallet,
    StorageLocation,
    WarehouseOperation,
)

DEMO_PALLETS = (
    ("B1", "DEMO-PLT-001", "DEMO-BC-001", "Electronic Components", 50),
    ("D1", "DEMO-PLT-002", "DEMO-BC-002", "Machine Parts", 120),
    ("C2", "DEMO-PLT-003", "DEMO-BC-003", "Safety Equipment", 25),
    ("E2", "DEMO-PLT-004", "DEMO-BC-004", "Packaging Materials", 200),
    ("A3", "DEMO-PLT-005", "DEMO-BC-005", "Industrial Tools", 40),
    ("D4", "DEMO-PLT-006", "DEMO-BC-006", "Electrical Cables", 80),
    ("B5", "DEMO-PLT-007", "DEMO-BC-007", "Spare Parts", 65),
)


class Command(BaseCommand):
    help = "Prepare reproducible warehouse demo data"

    @transaction.atomic
    def handle(self, *args, **options):
        users = self.seed_users()
        self.stdout.write()
        call_command("initialize_warehouse", stdout=self.stdout)

        self.stdout.write()
        if self.inventory_initialized():
            self.stdout.write("Existing warehouse data preserved.")
        else:
            self.seed_pallets(users[User.Role.TECHNICIAN])
            self.stdout.write()
            self.seed_history()
        self.stdout.write(self.style.SUCCESS("Demo setup completed successfully."))

    def seed_users(self):
        roles = (User.Role.ADMIN, User.Role.AUDITOR, User.Role.TECHNICIAN)
        credentials = {}
        for role in roles:
            username = os.environ.get(f"EVAL_{role}_USERNAME")
            password = os.environ.get(f"EVAL_{role}_PASSWORD")
            if not username or not password:
                raise CommandError(f"Missing demo credentials for {role}")
            credentials[role] = (username, password)

        if len({username for username, _ in credentials.values()}) != len(roles):
            raise CommandError("Demo usernames must be different.")

        users = {}
        for role, (username, password) in credentials.items():
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "is_active": True},
            )
            user.role = role
            user.is_active = True
            user.set_password(password)
            user.save(update_fields=["role", "is_active", "password"])
            users[role] = user
            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} demo user: {username}")
        return users

    def inventory_initialized(self):
        return (
            Pallet.objects.exists()
            or WarehouseOperation.objects.exists()
            or OccupancySnapshot.objects.exists()
            or StorageLocation.objects.filter(current_pallet__isnull=False).exists()
        )

    def seed_pallets(self, technician):
        for code, pallet_number, barcode, product_name, quantity in DEMO_PALLETS:
            location = StorageLocation.objects.select_for_update().get(
                code=code,
                is_transfer_point=False,
            )
            if location.current_pallet_id is not None:
                raise CommandError(f"Location {code} is already occupied.")

            pallet = Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                product_name=product_name,
                quantity=quantity,
            )
            location.current_pallet = pallet
            location.save(update_fields=["current_pallet"])

            WarehouseOperation.objects.create(
                operation_type=WarehouseOperation.OperationType.LOAD,
                pallet=pallet,
                location=location,
                performed_by=technician,
            )
            self.stdout.write(f"Loaded {pallet_number} into {code}")

    def seed_history(self):
        today = timezone.localdate()
        historical_counts = [5, 8, 12, 9, 14, 0]

        for days_ago, occupied_count in zip(range(6, 0, -1), historical_counts):
            OccupancySnapshot.objects.get_or_create(
                date=today - timedelta(days=days_ago),
                defaults={"occupied_count": occupied_count},
            )

        current_occupied = StorageLocation.objects.filter(
            is_transfer_point=False,
            current_pallet__isnull=False,
        ).count()
        OccupancySnapshot.objects.get_or_create(
            date=today,
            defaults={"occupied_count": current_occupied},
        )
        self.stdout.write("Occupancy history initialized.")
