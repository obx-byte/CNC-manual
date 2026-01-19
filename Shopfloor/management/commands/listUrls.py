"""
Django management command to list all available URLs in the project.
Prints the URL patterns defined in the project for inspection and debugging purposes.
"""

from django.core.management.base import BaseCommand
from django.urls import get_resolver


class Command(BaseCommand):
    """
    Django management command to list all available URLs in the project.
    """

    help = "List all available URLs in the project."

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Iterates through all URL patterns and prints them.
        """
        urls = get_resolver().url_patterns
        for url in urls:
            self.stdout.write(f"{url.pattern}")
