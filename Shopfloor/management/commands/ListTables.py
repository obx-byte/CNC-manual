"""
Django management command to list all tables in the database, ordered by name or size.
Also displays the total database size, media directory size, and their combined total.
"""

import os
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    """
    Django management command to list all tables in the database, ordered by name or size.
    Also displays the total database size, media directory size, and their combined total.
    """

    help = (
        "Lists all tables in the database, ordered by name or size, "
        "with total database and media size"
    )

    def add_arguments(self, parser):
        """
        Add custom command-line arguments for ordering the table list.

        Args:
            parser: The argument parser instance.
        """
        parser.add_argument(
            "--order",
            choices=["name", "size"],
            default="name",
            help="Specify the order of listing: name or size (default: name)",
        )

    def handle(self, *args, **options):
        """
        Main entry point for the management command.
        Lists tables, calculates sizes, and prints results.
        """
        try:
            order_by = options["order"]
            tables = self.get_tables(order_by)
            db_total_size_str = self.get_total_db_size()
            if not tables:
                self.stdout.write(
                    self.style.WARNING("No tables found in the public schema.")
                )
                return

            db_total_size_bytes = self.size_to_bytes(db_total_size_str)
            media_size_bytes = self.calculate_media_size()
            total_size_bytes = db_total_size_bytes + media_size_bytes

            self.print_table_info(tables, order_by)
            self.print_size_info(
                db_total_size_bytes, media_size_bytes, total_size_bytes
            )
        except Exception as e:
            raise CommandError(f"An error occurred: {e}") from e

    def get_tables(self, order_by):
        """
        Retrieve all tables in the public schema, ordered by name or size.

        Args:
            order_by (str): 'name' or 'size' for ordering.

        Returns:
            list: List of (table_name, size) tuples.
        """
        order_clause = (
            "table_name"
            if order_by == "name"
            else "pg_total_relation_size(quote_ident(table_name)) DESC"
        )
        query = f"""
            SELECT table_name, pg_size_pretty(pg_total_relation_size(quote_ident(table_name))) AS total_size
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY {order_clause};
        """
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    def get_total_db_size(self):
        """
        Get the total size of all tables in the public schema.

        Returns:
            str: Human-readable size string (e.g., '10 MB').
        """
        query = """
            SELECT pg_size_pretty(sum(pg_total_relation_size(quote_ident(table_name)))) AS total_size
            FROM information_schema.tables
            WHERE table_schema = 'public';
        """
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()[0]

    def calculate_media_size(self):
        """
        Calculate the total size of files in the media directory.

        Returns:
            int: Total size in bytes.
        """
        if not hasattr(settings, "MEDIA_ROOT") or not os.path.exists(
            settings.MEDIA_ROOT
        ):
            return 0
        total_size = 0
        for dirpath, _, filenames in os.walk(settings.MEDIA_ROOT):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                total_size += os.path.getsize(fp)
        return total_size

    def size_to_bytes(self, size_str):
        """
        Convert a human-readable size string to bytes.

        Args:
            size_str (str): Size string (e.g., '10 MB').

        Returns:
            int: Size in bytes.
        """
        size_str = size_str.strip()
        units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
        size, unit = size_str.split()
        return int(float(size) * units[unit])

    def human_readable_size(self, size_in_bytes):
        """
        Convert a size in bytes to a human-readable string.

        Args:
            size_in_bytes (int): Size in bytes.

        Returns:
            str: Human-readable size string.
        """
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size_in_bytes < 1024:
                return f"{size_in_bytes:.2f} {unit}"
            size_in_bytes /= 1024
        return f"{size_in_bytes:.2f} PB"  # fallback

    def print_table_info(self, tables, order_by):
        """
        Print the list of tables and their sizes.

        Args:
            tables (list): List of (table_name, size) tuples.
            order_by (str): Ordering method ('name' or 'size').
        """
        self.stdout.write(f"\nTables ordered by {order_by}:")
        for table_name, size in tables:
            self.stdout.write(f"- {table_name} ({size})")

    def print_size_info(self, db_size, media_size, total_size):
        """
        Print the database, media, and total size information in a human-readable format.

        Args:
            db_size (int): Database size in bytes.
            media_size (int): Media directory size in bytes.
            total_size (int): Combined total size in bytes.
        """
        db = self.human_readable_size(db_size)
        media = self.human_readable_size(media_size)
        total = self.human_readable_size(total_size)
        self.stdout.write(self.style.SUCCESS(f"\nTables Size: {db}"))
        self.stdout.write(self.style.SUCCESS(f"Media Size: {media}"))
        self.stdout.write(self.style.SUCCESS(f"Total Size: {total}\n"))
