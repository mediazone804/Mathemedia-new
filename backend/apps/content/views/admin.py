"""
Admin views: full CRUD, every action requires a valid JWT belonging to
a staff user. ModelViewSet (not ReadOnlyModelViewSet) because the admin
panel genuinely needs to create/update/delete.
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from apps.content.models import Speaker, Report, Video
from apps.content.serializers import (
    SpeakerAdminSerializer, ReportAdminSerializer, VideoAdminSerializer,
)


class SpeakerAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]  # requires request.user.is_staff == True
    serializer_class = SpeakerAdminSerializer
    queryset = Speaker.objects.all()


class ReportAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = ReportAdminSerializer
    queryset = Report.objects.all()  # includes inactive ones, unlike the public view


class VideoAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser]
    serializer_class = VideoAdminSerializer
    queryset = Video.objects.all().select_related('speaker', 'report')