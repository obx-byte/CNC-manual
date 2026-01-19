"""
Django management command to find unused static files in the static directory.
Lists files in the static directory that have a size of zero bytes.
"""

import os
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """
    Django management command to find unused static files in the static directory.
    """

    help = "Find unused static files"

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Scans the static directory for files with zero size and prints the result.
        """
        static_path = os.path.join(settings.BASE_DIR, "static")
        unused_files = [
            f
            for f in os.listdir(static_path)
            if os.stat(os.path.join(static_path, f)).st_size == 0
        ]

        if unused_files:
            self.stdout.write(f"🛑 Unused static files: {unused_files}")
        else:
            self.stdout.write("✅ No unused static files found.")
