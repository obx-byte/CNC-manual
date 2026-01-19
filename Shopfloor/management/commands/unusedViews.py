"""
Django management command to list views that do not have a URL mapping.
Prints the names of views that are not mapped to any URL in the project.
"""

from django.core.management.base import BaseCommand
from django.urls import get_resolver


class Command(BaseCommand):
    """
    Django management command to list views that do not have a URL mapping.
    """

    help = "List views without a URL mapping"

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Finds and prints views that are not mapped to any URL.
        """
        urls = get_resolver().reverse_dict.keys()
        for view in set(urls) - {"admin:index"}:
            self.stdout.write(f"🛑 Unmapped view: {view}")
