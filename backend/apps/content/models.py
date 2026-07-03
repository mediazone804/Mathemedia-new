from django.db import models


class Speaker(models.Model):
    """A host or guest who appears in podcasts/takes. Its own model
    (not a text field) so we can add speaker bio pages, filter videos
    by speaker, etc. later without a migration."""

    name = models.CharField(max_length=200)
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="e.g. 'CMO, Brand India' or 'Host'",
    )
    photo = models.ImageField(upload_to='speakers/', blank=True, null=True)
    bio = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return self.name


class Report(models.Model):
    """A downloadable PDF report. Download counts are NOT stored here —
    they're computed live from related ReportDownload rows (in the
    downloads app), so the count can never drift out of sync."""

    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    pdf_file = models.FileField(upload_to='reports/%Y/')
    report_year = models.PositiveIntegerField()
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive reports are hidden from the public site but kept for records.",
    )
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-report_year']

    def __str__(self):
        return f"{self.title} ({self.report_year})"


class Video(models.Model):
    """Covers all three video sections: full podcasts, 3-minute takes,
    and report-summary clips. video_type decides where it shows up;
    report links a video to a specific Report when relevant."""

    class VideoType(models.TextChoices):
        PODCAST = 'podcast', 'Full Podcast'
        TAKE = 'take', '3-Minute Take'
        REPORT_SUMMARY = 'report_summary', 'Report Summary'
        FEATURED = 'featured', 'Featured / Hero'

    title = models.CharField(max_length=300)
    youtube_id = models.CharField(
        max_length=20,
        blank=True,
        help_text="Just the YouTube video ID, e.g. 'dCbzMYPeRh0' — not the full URL.",
    )
    video_file = models.FileField(upload_to='videos/%Y/', blank=True, null=True)

    speaker = models.ForeignKey(
        Speaker, on_delete=models.SET_NULL, null=True, blank=True, related_name='videos'
    )
    report = models.ForeignKey(
        Report, on_delete=models.SET_NULL, null=True, blank=True, related_name='summary_videos'
    )
    video_type = models.CharField(max_length=20, choices=VideoType.choices, default=VideoType.PODCAST)
    duration_minutes = models.PositiveIntegerField(default=0)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', '-created_at']

    def __str__(self):
        return f"{self.title} [{self.get_video_type_display()}]"

    def clean(self):
        from django.core.exceptions import ValidationError
        if not self.youtube_id and not self.video_file:
            raise ValidationError("A video needs either a youtube_id or an uploaded video_file.")