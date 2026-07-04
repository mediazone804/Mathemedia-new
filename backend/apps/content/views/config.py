import json
from pathlib import Path
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings

CONFIG_PATH = Path(settings.BASE_DIR) / 'site_config.json'

DEFAULT_CONFIG = {
    "navbar": {
        "brandName": "MatheMedia",
        "links": ["Home", "Podcasts", "Reports", "3-Minute Takes", "About"]
    },
    "hero": {
        "headline": "All Media Is No Longer Just Communication. It Drives Commerce, Reputation, and Customer Experience.",
        "subtext": "MatheMedia, hosted by Shripad Kulkarni, brings India's leading marketing and technology voices together to decode the new media playbook for decision-makers."
    },
    "about": {
        "paragraph1": "MatheMedia brings you unfiltered conversations with India's marketing leaders — no synthesis, no editorial framing; just direct access to the thinking that shapes brands.",
        "paragraph2": "Each conversation is available in full. Short takes highlight specific insights. All content is organized by speaker and topic for easy navigation."
    },
    "footer": {
        "tagline": "Marketing conversations for decision-makers.",
        "phone": "+91 9769221100",
        "whatsapp": "https://wa.me/919769221100",
        "email": "info@mathemedia.com",
        "youtube": "https://www.youtube.com/@mathemediabyshripad",
        "linkedin": "#",
        "twitter": "#",
        "copyright": "© 2026 MatheMedia. All rights reserved."
    },
    "chatbot": {
        "name": "MatheMedia Assistant",
        "welcomeMessage": "I'm your AI assistant. I can help you:",
        "quickActions": [
            "Tell me about MatheMedia",
            "Show me conversations",
            "Who are the speakers?",
            "How can I contact you?"
        ]
    }
}


class SiteConfigView(APIView):

    def get(self, request):
        """Public — anyone can read the site config."""
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, 'r') as f:
                config = json.load(f)
        else:
            config = DEFAULT_CONFIG
        return Response(config)

    def patch(self, request):
        """Admin only — merge incoming changes into existing config."""
        if not request.user.is_staff:
            from rest_framework import status
            return Response({'error': 'Admin only.'}, status=status.HTTP_403_FORBIDDEN)

        current = DEFAULT_CONFIG.copy()
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, 'r') as f:
                current = json.load(f)

        # Deep merge — only update keys that were sent,
        # leave everything else untouched.
        for section, values in request.data.items():
            if section in current and isinstance(values, dict):
                current[section].update(values)
            else:
                current[section] = values

        with open(CONFIG_PATH, 'w') as f:
            json.dump(current, f, indent=2)

        return Response(current)