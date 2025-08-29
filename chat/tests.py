from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import ChatSession, Message, Plugin

class ModelTests(TestCase):
    def test_create_chat_session(self):
        session = ChatSession.objects.create()
        self.assertIsNotNone(session.id)
        self.assertEqual(session.context, {})

    def test_create_message(self):
        session = ChatSession.objects.create()
        message = Message.objects.create(
            session=session, text="Hello", sender=Message.SENDER_USER
        )
        self.assertEqual(message.session, session)
        self.assertEqual(message.text, "Hello")
        self.assertEqual(message.sender, Message.SENDER_USER)

    def test_create_plugin(self):
        plugin = Plugin.objects.create(
            name="Test Plugin", module_path="chat.plugins.test.TestPlugin"
        )
        self.assertEqual(plugin.name, "Test Plugin")
        self.assertEqual(plugin.module_path, "chat.plugins.test.TestPlugin")
        self.assertTrue(plugin.enabled)

class ChatMessageViewTests(APITestCase):
    def test_create_new_session_fallback(self):
        """
        Test that a new session is created and the fallback response is returned.
        """
        url = reverse('chat-message')
        data = {'message': 'Hello'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('session_id', response.data)
        self.assertEqual(
            response.data['bot_response']['text'],
            "I'm sorry, I don't understand. Could you please rephrase?"
        )
        self.assertEqual(ChatSession.objects.count(), 1)

    def test_invalid_session_id(self):
        url = reverse('chat-message')
        data = {'session_id': 'invalid-uuid', 'message': 'Hello'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_missing_message(self):
        url = reverse('chat-message')
        data = {}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class PluginIntegrationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        # This method is run once for the class.
        # The echo_plugin migration should have already run and created this.
        # We just retrieve it.
        cls.echo_plugin = Plugin.objects.get(module_path="chat.plugins.echo.EchoPlugin")

    def test_echo_plugin_handles_message(self):
        """
        Test that the EchoPlugin correctly handles a message.
        """
        self.echo_plugin.enabled = True
        self.echo_plugin.save()

        url = reverse('chat-message')
        data = {'message': 'echo Hello, world!'}
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['bot_response']['text'], 'Hello, world!')

    def test_fallback_when_echo_plugin_disabled(self):
        """
        Test that the fallback response is used when the EchoPlugin is disabled.
        """
        self.echo_plugin.enabled = False
        self.echo_plugin.save()

        url = reverse('chat-message')
        data = {'message': 'echo Hello, world!'}
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data['bot_response']['text'],
            "I'm sorry, I don't understand. Could you please rephrase?"
        )

    def test_fallback_when_message_not_for_echo_plugin(self):
        """
        Test that the fallback response is used for a message not handled by any plugin.
        """
        self.echo_plugin.enabled = True
        self.echo_plugin.save()

        url = reverse('chat-message')
        data = {'message': 'Just a regular message'}
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data['bot_response']['text'],
            "I'm sorry, I don't understand. Could you please rephrase?"
        )
