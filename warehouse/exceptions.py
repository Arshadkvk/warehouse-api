from rest_framework import status
from rest_framework.exceptions import APIException


class WarehouseConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Warehouse operation conflict."
    default_code = "warehouse_conflict"


class WarehouseUnavailable(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = (
        "The warehouse is temporarily busy. "
        "Refresh the warehouse and try again."
    )
    default_code = "warehouse_unavailable"
