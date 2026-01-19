"""
Django management command to show the total size of the current database.
Executes a SQL query to fetch and display the database size in a human-readable format.
"""

from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    """
    Django management command to display the size of the database.
    """

    help = "Show the size of the database"

    def handle(self, *args, **kwargs):
        """
        Execute the command to fetch and print the database size.
        """
        cursor = connection.cursor()
        cursor.execute("SELECT pg_size_pretty(pg_database_size(current_database()));")
        size = cursor.fetchone()[0]

        self.stdout.write(self.style.SUCCESS(f"Database size: {size}"))
