"""
Django management command to display the size of each table in the database.
Executes a SQL query to fetch and display table sizes in a human-readable format.
"""

from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    """
    Django management command to display the size of each table in the database.
    """

    help = "Displays the size of each table in the database"

    def handle(self, *args, **options):
        """
        Execute the command to fetch and print the size of each table in the database.
        """
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT 
                    tablename AS table_name, 
                    pg_size_pretty(pg_total_relation_size(tablename::text)) AS total_size,
                    pg_size_pretty(pg_relation_size(tablename::text)) AS table_size,
                    pg_size_pretty(pg_indexes_size(tablename::text)) AS index_size
                FROM pg_tables
                WHERE schemaname = 'public'
                ORDER BY pg_total_relation_size(tablename::text) DESC;
            """
            )
            tables = cursor.fetchall()

        self.stdout.write(
            f"{'Table Name':<30} {'Total Size':<15} "
            f"{'Table Size':<15} {'Index Size':<15}"
        )
        self.stdout.write("=" * 80)
        for table in tables:
            self.stdout.write(
                f"{table[0]:<30} {table[1]:<15} {table[2]:<15} {table[3]:<15}"
            )
