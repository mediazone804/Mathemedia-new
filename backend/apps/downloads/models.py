from django.db import models
from apps.content.models import Report


class ReportDownload(models.Model):
    """One row per report-download form submission. This is the
    server-side replacement for localStorage — every visitor's download
    lands in the same table, regardless of their browser/device, so the
    admin can see a true total count."""

    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='downloads')
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)

    # Useful for basic abuse/spam visibility later; not used for anything else.
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)

    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-downloaded_at']
        indexes = [
            models.Index(fields=['report', 'downloaded_at']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return f"{self.full_name} → {self.report.title} ({self.downloaded_at:%Y-%m-%d %H:%M})"