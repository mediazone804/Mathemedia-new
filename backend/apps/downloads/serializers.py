"""
Used when a visitor submits the "Download Report" form. ip_address and
user_agent are deliberately NOT in this serializer's writable fields —
the visitor's browser never sends those; the view fills them in itself
from the request, so nobody can spoof a fake IP through the form.
"""
from rest_framework import serializers
from apps.downloads.models import ReportDownload


class ReportDownloadCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportDownload
        fields = ['report', 'full_name', 'email', 'phone', 'company']


class ReportDownloadAdminSerializer(serializers.ModelSerializer):
    """Used by the admin stats view to list individual download records.
    Unlike the create serializer above, this exposes every field — the
    admin is allowed to see ip_address, downloaded_at, etc."""

    report_title = serializers.CharField(source='report.title', read_only=True)

    class Meta:
        model = ReportDownload
        fields = [
            'id', 'report', 'report_title', 'full_name', 'email',
            'phone', 'company', 'ip_address', 'downloaded_at',
        ]