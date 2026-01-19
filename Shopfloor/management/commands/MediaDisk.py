"""
Django management command to show the total size of the media directory.
Calculates  the total size of all files in MEDIA_ROOT in megabytes.
"""

import os
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    """
    Django management command to show the total size of the media directory.
    """

    help = "Show the total size of the media directory"

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Calculates the total size of all files in MEDIA_ROOT  the result in MB.
        """

        media_root = settings.MEDIA_ROOT
        total_size = 0

        for dirpath, _, filenames in os.walk(media_root):
            for f in filenames:
                total_size += os.path.getsize(os.path.join(dirpath, f))

        self.stdout.write(f"Total Media Size: {total_size / (1024 * 1024):.2f} MB")
