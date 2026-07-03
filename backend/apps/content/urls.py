from django.urls import path, include
from rest_framework.routers import DefaultRouter

from apps.content.views import (
    SpeakerListView, ReportListView, VideoListView,
    SpeakerAdminViewSet, ReportAdminViewSet, VideoAdminViewSet,
)

admin_router = DefaultRouter()
admin_router.register('admin/speakers', SpeakerAdminViewSet, basename='admin-speaker')
admin_router.register('admin/reports', ReportAdminViewSet, basename='admin-report')
admin_router.register('admin/videos', VideoAdminViewSet, basename='admin-video')

urlpatterns = [
    # Public, read-only
    path('speakers/', SpeakerListView.as_view(), name='public-speakers'),
    path('reports/', ReportListView.as_view(), name='public-reports'),
    path('videos/', VideoListView.as_view(), name='public-videos'),

    # Admin CRUD, JWT + is_staff required
    path('', include(admin_router.urls)),
]