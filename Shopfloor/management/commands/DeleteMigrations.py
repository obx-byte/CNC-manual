"""
Django management command to delete all migration files in the project.
Searches for migration directories and removes all migration Python files except __init__.py.
"""

import os
import glob
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    """
    Django management command to delete all migration files in the project.
    Searches for migration directories and removes all migration Python files except __init__.py.
    """

    help = "Delete all migration files in the project."

    def handle(self, *args, **kwargs):
        """
        Main entry point for the management command.
        Deletes migration files and prints the result.
        """
        base_dir = settings.BASE_DIR

        migration_dirs = glob.glob(
            os.path.join(base_dir, "**/migrations"), recursive=True
        )

        for migration_dir in migration_dirs:
            if os.path.isdir(migration_dir):
                for filename in os.listdir(migration_dir):
                    if filename != "__init__.py" and filename.endswith(".py"):
                        file_path = os.path.join(migration_dir, filename)
                        try:
                            os.remove(file_path)
                            self.stdout.write(f"Deleted: {file_path}")
                        except (OSError, IOError) as e:
                            self.stderr.write(f"Error deleting {file_path}: {str(e)}")

        self.stdout.write(self.style.SUCCESS("All migration files have been deleted."))
