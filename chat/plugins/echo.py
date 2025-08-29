from .base import BasePlugin

class EchoPlugin(BasePlugin):
    """
    A simple plugin that echoes the user's message if it starts with 'echo'.
    """
    def handle(self, message: str, context: dict) -> str | None:
        if message.lower().startswith('echo '):
            return message[5:] # Return the text after 'echo '
        return None
