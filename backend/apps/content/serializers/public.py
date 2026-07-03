
from rest_framework import serializers
from apps.content.models import Speaker, Report, Video


class SpeakerPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Speaker
        fields = ['id', 'name', 'title', 'photo', 'bio']


class VideoPublicSerializer(serializers.ModelSerializer):
    speaker = SpeakerPublicSerializer(read_only=True)

    class Meta:
        model = Video
        fields = ['id', 'title', 'youtube_id', 'video_file', 'speaker', 'video_type', 'duration_minutes']


class ReportPublicSerializer(serializers.ModelSerializer):
    download_count = serializers.SerializerMethodField()
    summary_videos = VideoPublicSerializer(many=True, read_only=True)

    class Meta:
        model = Report
        fields = ['id', 'title', 'description', 'pdf_file', 'report_year', 'download_count', 'summary_videos']

    def get_download_count(self, obj):
        return obj.downloads.count()
# "@ | Out-File -FilePath public.py -Encoding utf8