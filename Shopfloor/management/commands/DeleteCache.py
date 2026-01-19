"""
Django management command to clear the Django cache.
Provides a command-line interface to execute cache.clear() and print a success message.
"""

from django.core.management.base import BaseCommand
from django.core.cache import cache


class Command(BaseCommand):
    """
    Django management command to clear the Django cache.
    Executes cache.clear() and prints a success message.
    """

    help = "Clears Django cache."

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Clears the Django cache and prints a success message.
        """
        cache.clear()
        self.stdout.write(self.style.SUCCESS("Cache cleared successfully!"))
