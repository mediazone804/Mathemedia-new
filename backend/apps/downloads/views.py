"""
Two jobs live here:
  1. CreateDownloadView — public, called by the "Download Report" form.
     This is the real replacement for the old localStorage hack: every
     visitor's submission lands in the same database table.
  2. DownloadStatsView  — admin-only, gives counts + recent records for
     the admin panel's dashboard.
"""
from django.db.models import Count
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content.models import Report
from apps.downloads.models import ReportDownload
from apps.downloads.serializers import (
    ReportDownloadCreateSerializer, ReportDownloadAdminSerializer,
)


def _client_ip(request):
    """Reads the visitor's real IP. Most hosts (including PythonAnywhere)
    sit behind a proxy, so the real IP arrives in a forwarded header
    rather than being the direct connection address."""
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class CreateDownloadView(generics.CreateAPIView):
    """POST here logs one download. ip_address/user_agent are filled in
    server-side from the request itself, not from the JSON body the
    visitor's browser sends."""

    permission_classes = [AllowAny]
    serializer_class = ReportDownloadCreateSerializer

    def perform_create(self, serializer):
        serializer.save(
            ip_address=_client_ip(self.request),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')[:300],
        )


class DownloadStatsView(APIView):
    """Admin dashboard summary: total downloads, per-report breakdown,
    and the most recent submissions — one endpoint instead of several."""

    permission_classes = [IsAdminUser]

    def get(self, request):
        total = ReportDownload.objects.count()

        per_report = (
            Report.objects.annotate(download_total=Count('downloads'))
            .values('id', 'title', 'download_total')
            .order_by('-download_total')
        )

        recent = ReportDownload.objects.select_related('report')[:20]
        recent_data = ReportDownloadAdminSerializer(recent, many=True).data

        return Response({
            'total_downloads': total,
            'by_report': list(per_report),
            'recent': recent_data,
        }, status=status.HTTP_200_OK)