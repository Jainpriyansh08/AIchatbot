from django.core.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import ChatSession, Message
from .serializers import MessageSerializer
from .plugin_manager import plugin_manager

class ChatMessageView(APIView):
    """
    Handles chat messages.
    """
    def post(self, request, *args, **kwargs):
        session_id = request.data.get('session_id')
        message_text = request.data.get('message')

        if not message_text:
            return Response(
                {'error': 'Message text is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id)
            except (ChatSession.DoesNotExist, ValidationError):
                return Response(
                    {'error': 'Invalid session_id.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            session = ChatSession.objects.create()

        # Save the user's message
        Message.objects.create(
            session=session,
            text=message_text,
            sender=Message.SENDER_USER
        )

        # Process the message using the plugin manager
        bot_response_text = plugin_manager.process_message(
            message=message_text,
            context=session.context
        )

        # Save the bot's message
        bot_message = Message.objects.create(
            session=session,
            text=bot_response_text,
            sender=Message.SENDER_BOT
        )

        serializer = MessageSerializer(bot_message)
        response_data = {
            'session_id': str(session.id),
            'bot_response': serializer.data
        }
        return Response(response_data, status=status.HTTP_201_CREATED)
