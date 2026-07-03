"""
Public views: read-only, no auth required, only show is_active=True
content. ListAPIView only exposes a list action — there's no create/
update/delete handler wired up at all, so even a POST request here has
nothing to call. That's a structural guarantee, not just a permission check.
"""
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.content.models import Speaker, Report, Video
from apps.content.serializers import (
    SpeakerPublicSerializer, ReportPublicSerializer, VideoPublicSerializer,
)


class SpeakerListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = SpeakerPublicSerializer
    queryset = Speaker.objects.all()


class ReportListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ReportPublicSerializer
    queryset = Report.objects.filter(is_active=True)


class VideoListView(generics.ListAPIView):
    """Supports ?type=podcast / ?type=take / ?type=report_summary /
    ?type=featured via a query param, so Angular can request exactly
    the section it needs instead of filtering everything client-side."""

    permission_classes = [AllowAny]
    serializer_class = VideoPublicSerializer

    def get_queryset(self):
        queryset = Video.objects.filter(is_active=True).select_related('speaker')
        video_type = self.request.query_params.get('type')
        if video_type:
            queryset = queryset.filter(video_type=video_type)
        return queryset