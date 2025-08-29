import uuid
from django.db import models

class ChatSession(models.Model):
    """
    Represents a single chat session.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    context = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return str(self.id)

class Message(models.Model):
    """
    Represents a single message within a chat session.
    """
    SENDER_USER = 'user'
    SENDER_BOT = 'bot'
    SENDER_CHOICES = [
        (SENDER_USER, 'User'),
        (SENDER_BOT, 'Bot'),
    ]

    session = models.ForeignKey(ChatSession, related_name='messages', on_delete=models.CASCADE)
    text = models.TextField()
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.sender}: {self.text[:50]}'

class Plugin(models.Model):
    """
    Represents an extensible plugin for the chatbot.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    enabled = models.BooleanField(default=True)
    # The module path to the plugin's logic, e.g., "chat.plugins.weather.WeatherPlugin"
    module_path = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name
