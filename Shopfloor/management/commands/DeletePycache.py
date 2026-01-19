"""
Django management command to remove all __pycache__ directories in the project.
Recursively searches for and deletes all __pycache__ folders from the current working directory.
"""

import os
import shutil
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """
    Django management command to remove all __pycache__ directories in the project.
    Recursively searches for and deletes all __pycache__ folders from the current working directory.
    """

    help = "Remove all __pycache__ directories in the project."

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Walks through the project directory, deletes __pycache__ folders, and prints the result.
        """
        base_dir = os.getcwd()
        pycache_count = 0

        for root, dirs, _ in os.walk(base_dir):
            for directory in dirs:
                if directory == "__pycache__":
                    full_path = os.path.join(root, directory)
                    shutil.rmtree(full_path)
                    pycache_count += 1
                    self.stdout.write(f"Removed: {full_path}")

        if pycache_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Removed {pycache_count} '__pycache__' directories."
                )
            )
        else:
            self.stdout.write(self.style.WARNING("No '__pycache__' directories found."))
