import abc

class BasePlugin(abc.ABC):
    """
    Abstract base class for all plugins.
    """
    @abc.abstractmethod
    def handle(self, message: str, context: dict) -> str | None:
        """
        Process the user's message and return a response.

        :param message: The user's message text.
        :param context: The current chat session context.
        :return: The bot's response text, or None if the plugin cannot handle the message.
        """
        raise NotImplementedError
