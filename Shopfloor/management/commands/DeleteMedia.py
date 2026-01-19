"""Delete orphaned media files management command."""

import os
from django.core.management.base import BaseCommand
from django.conf import settings
from django.apps import apps
from django.db import models


class Command(BaseCommand):
    """Management command to delete orphaned media files."""

    help = "Delete orphaned media files"

    def handle(self, *args, **kwargs):
        """Main entry point for command."""
        media_root = settings.MEDIA_ROOT

        if not media_root:
            self.stderr.write(
                self.style.ERROR("MEDIA_ROOT is not defined in settings.")
            )
            return

        media_files = self.get_all_media_files(media_root)
        db_files = self.get_all_db_files()
        orphaned_files = media_files - db_files

        self.delete_orphaned_files(orphaned_files, media_root)
        self.stdout.write(self.style.SUCCESS("Orphaned file cleanup completed."))

    def get_all_media_files(self, media_root):
        """Get all media file paths."""
        media_files = set()
        for root, _, files in os.walk(media_root):
            for filename in files:
                file_path = os.path.relpath(os.path.join(root, filename), media_root)
                media_files.add(file_path)
        return media_files

    def get_all_db_files(self):
        """Get all file paths referenced in DB."""
        db_files = set()
        for model in apps.get_models():
            for field in model._meta.fields:
                if isinstance(field, (models.FileField, models.ImageField)):
                    for instance in model.objects.all():
                        file_field = getattr(instance, field.name)
                        if file_field and file_field.name:
                            db_files.add(file_field.name)
        return db_files

    def delete_orphaned_files(self, orphaned_files, media_root):
        """Delete orphaned files from media directory."""
        for orphaned_file in orphaned_files:
            file_path = os.path.join(media_root, orphaned_file)
            try:
                os.remove(file_path)
                self.stdout.write(self.style.SUCCESS(f"Deleted: {orphaned_file}"))
            except (OSError, IOError) as e:
                self.stderr.write(
                    self.style.ERROR(f"Failed to delete {orphaned_file}: {e}")
                )
