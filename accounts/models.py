from django.db import models


from django.contrib.auth.models import AbstractUser


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        AUDITOR = "AUDITOR", "Auditor"
        TECHNICIAN = "TECHNICIAN", "Technician"

    role = models.CharField(
        max_length=20, choices=Role.choices, default=Role.TECHNICIAN
    )

    def __str__(self):
        return f"{self.username} ({self.role})"
