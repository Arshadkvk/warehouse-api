from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def health_check(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check),
    path("api/auth/", include("accounts.urls")),
    path("api/warehouse/", include("warehouse.urls")),
    path("api/dashboard/", include("dashboard.urls")),
    path("api/users/", include("accounts.user_urls")),
]
