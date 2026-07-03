from django.urls import path
from apps.downloads.views import CreateDownloadView, DownloadStatsView

urlpatterns = [
    path('', CreateDownloadView.as_view(), name='create-download'),       # POST /api/downloads/
    path('stats/', DownloadStatsView.as_view(), name='download-stats'),   # GET  /api/downloads/stats/
]