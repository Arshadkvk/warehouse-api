from rest_framework import serializers

from .models import Pallet, Shuttle, StorageLocation


class PalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "loaded_at",
            "unloaded_at",
        ]
        read_only_fields = fields


class StorageLocationSerializer(serializers.ModelSerializer):
    current_pallet = PalletSerializer(read_only=True)
    is_occupied = serializers.BooleanField(read_only=True)

    class Meta:
        model = StorageLocation
        fields = [
            "id",
            "code",
            "row",
            "column",
            "is_transfer_point",
            "is_occupied",
            "current_pallet",
        ]
        read_only_fields = fields


class LoadPalletSerializer(serializers.Serializer):
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    product_name = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1, max_value=2147483647)
    destination = serializers.RegexField(regex=r"^[A-E][1-5]$")

    def validate_destination(self, value):
        if value == "A1":
            raise serializers.ValidationError(
                "A1 is a transfer point and cannot be used for storage."
            )
        return value


class UnloadPalletSerializer(serializers.Serializer):
    location = serializers.RegexField(regex=r"^[A-E][1-5]$")
    pallet_id = serializers.IntegerField(min_value=1)

    def validate_location(self, value):
        if value == "A1":
            raise serializers.ValidationError("Cannot unload from the transfer point.")
        return value


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ["identifier", "status", "battery_percentage"]
        read_only_fields = fields
