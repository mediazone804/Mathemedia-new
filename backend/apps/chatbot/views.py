"""
Server-side proxy to Groq's chat completion API. The frontend calls
THIS endpoint with just the user's message; this view attaches the
secret API key (read from .env, never sent to the browser) and forwards
the request to Groq, then relays the response back.
"""
import requests
from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content.models import Speaker, Video, Report

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def _build_knowledge_base():
    """Pulls live content from the database instead of the old hardcoded
    knowledgeBase object in chatbot.js — so the chatbot's answers update
    automatically whenever the admin adds/edits speakers, videos, or reports."""
    speakers = Speaker.objects.values_list('name', 'title')
    videos = Video.objects.filter(is_active=True).values_list('title', 'duration_minutes')
    reports = Report.objects.filter(is_active=True).values_list('title', 'report_year')

    speakers_text = "; ".join(f"{name} - {title}" for name, title in speakers) or "None listed yet."
    videos_text = "; ".join(f"{title} ({mins} min)" for title, mins in videos) or "None listed yet."
    reports_text = "; ".join(f"{title} ({year})" for title, year in reports) or "None listed yet."

    return speakers_text, videos_text, reports_text


def _clean_response_prefix(text: str) -> str:
    """Strips filler openers like 'According to the website content,' for
    a cleaner chat experience — same intent as the old JS cleanResponsePrefix."""
    import re
    prefixes = [
        r"^According to the website content,?\s*",
        r"^Based on the website content,?\s*",
        r"^As per the (website )?content,?\s*",
        r"^From the website content,?\s*",
        r"^According to the (page|site),?\s*",
    ]
    cleaned = text.strip()
    for pattern in prefixes:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip() or text


class ChatbotMessageView(APIView):
    """POST {message, history} -> {reply}
    history is optional: a list of {role, content} pairs for short-term
    conversational context, same shape as the old conversationHistory."""

    permission_classes = [AllowAny]

    def post(self, request):
        user_message = request.data.get('message', '').strip()
        history = request.data.get('history', [])

        if not user_message:
            return Response({'error': 'message is required'}, status=status.HTTP_400_BAD_REQUEST)

        if not settings.GROQ_API_KEY:
            return Response(
                {'error': 'Chatbot is not configured on the server.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        speakers_text, videos_text, reports_text = _build_knowledge_base()

        system_prompt = f"""You are MatheMedia's AI assistant.

Answer using the curated knowledge below. If the answer isn't there, say you couldn't find it.

IMPORTANT: Reply directly and naturally. Do NOT use phrases like "According to the website content" — just give the answer.

Speakers: {speakers_text}
Videos: {videos_text}
Reports: {reports_text}
"""

        messages = [{"role": "system", "content": system_prompt}]
        # Only trust role/content keys from history — never forward
        # arbitrary fields a malicious client might inject.
        for turn in history[-6:]:
            role = turn.get('role')
            content = turn.get('content')
            if role in ('user', 'assistant') and content:
                messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_message})

        try:
            groq_response = requests.post(
                GROQ_URL,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": messages,
                    "temperature": 0.3,
                    "max_tokens": 500,
                },
                timeout=15,
            )
            groq_response.raise_for_status()
            data = groq_response.json()
            reply = data["choices"][0]["message"]["content"]
            reply = _clean_response_prefix(reply)
        except requests.exceptions.RequestException:
            return Response(
                {'error': "Error connecting to AI."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response({'reply': reply}, status=status.HTTP_200_OK)