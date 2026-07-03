# @"
from rest_framework import serializers
from apps.content.models import Speaker, Report, Video


class SpeakerAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Speaker
        fields = '__all__'


class ReportAdminSerializer(serializers.ModelSerializer):
    download_count = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def get_download_count(self, obj):
        return obj.downloads.count()


class VideoAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']

    def validate(self, attrs):
        youtube_id = attrs.get('youtube_id', getattr(self.instance, 'youtube_id', ''))
        video_file = attrs.get('video_file', getattr(self.instance, 'video_file', None))
        if not youtube_id and not video_file:
            raise serializers.ValidationError('Provide either a youtube_id or upload a video_file.')
        return attrs
# "@ | Out-File -FilePath admin.py -Encoding utf8