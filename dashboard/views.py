from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrAuditor

from .services import get_dashboard_data


class DashboardAPIView(APIView):
    permission_classes = [IsAdminOrAuditor]

    def get(self, request):
        return Response(get_dashboard_data())
