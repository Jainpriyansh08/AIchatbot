import importlib
import pkgutil
import logging
from typing import Type

from .plugins.base import BasePlugin

# Configure logger
logger = logging.getLogger(__name__)

class PluginManager:
    """
    Manages the discovery, loading, and execution of plugins.
    """
    def __init__(self):
        self.plugins = self._load_plugins()

    def _load_plugins(self) -> dict[str, Type[BasePlugin]]:
        """
        Discover and load all available plugin classes from the chat.plugins package.

        This method iterates through all modules in the chat.plugins package,
        imports them, and looks for classes that are subclasses of BasePlugin.

        Returns:
            A dictionary mapping the full module path of a plugin class to the class itself.
            e.g., {'chat.plugins.echo.EchoPlugin': <class 'chat.plugins.echo.EchoPlugin'>}
        """
        loaded_plugins = {}
        try:
            import chat.plugins as plugins_package
        except ImportError:
            logger.error("The 'chat.plugins' package could not be found.")
            return {}

        for _, name, _ in pkgutil.iter_modules(plugins_package.__path__, f"{plugins_package.__name__}."):
            if name.endswith('.base'):
                continue

            try:
                module = importlib.import_module(name)
                for attribute_name in dir(module):
                    attribute = getattr(module, attribute_name)
                    if (
                        isinstance(attribute, type) and
                        issubclass(attribute, BasePlugin) and
                        attribute is not BasePlugin
                    ):
                        # The key is the full path to the class, e.g., "chat.plugins.echo.EchoPlugin"
                        module_path = f"{name}.{attribute_name}"
                        loaded_plugins[module_path] = attribute
                        logger.info(f"Discovered plugin: {module_path}")
            except ImportError as e:
                logger.error(f"Could not import module {name}. Error: {e}")

        return loaded_plugins

    def get_plugin_class(self, module_path: str) -> Type[BasePlugin] | None:
        """
        Retrieves a loaded plugin class by its module path.
        """
        return self.plugins.get(module_path)

    def process_message(self, message: str, context: dict) -> str:
        """
        Process a message by passing it to all enabled plugins in order.
        The first plugin to return a response will be used.
        """
        # It's important to import the Plugin model here to avoid circular dependencies
        # at app startup, since this file is imported to create the singleton.
        from .models import Plugin

        enabled_plugins_qs = Plugin.objects.filter(enabled=True)

        for db_plugin in enabled_plugins_qs:
            plugin_class = self.get_plugin_class(db_plugin.module_path)
            if plugin_class:
                try:
                    plugin_instance = plugin_class()
                    response = plugin_instance.handle(message=message, context=context)
                    if response is not None:
                        logger.info(f"Message handled by plugin: {db_plugin.module_path}")
                        return response
                except Exception as e:
                    logger.error(f"Error executing plugin {db_plugin.module_path}: {e}")

        logger.info("No plugin handled the message. Returning default fallback response.")
        return "I'm sorry, I don't understand. Could you please rephrase?"


# A singleton instance of the plugin manager to be used across the application.
# This ensures that plugins are discovered and loaded only once at startup.
plugin_manager = PluginManager()
