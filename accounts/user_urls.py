from django.urls import path

from .views import ResetUserPasswordAPIView, UserDetailAPIView, UserListCreateAPIView

urlpatterns = [
    path("", UserListCreateAPIView.as_view(), name="user-list-create"),
    path("<int:pk>/", UserDetailAPIView.as_view(), name="user-detail"),
    path(
        "<int:pk>/reset-password/",
        ResetUserPasswordAPIView.as_view(),
        name="user-reset-password",
    ),
]
