"""Management command to clear user sessions or fetch user details."""

import json
import requests
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    """Management command for user session and details."""

    help = "Clear All Users Session's"

    def add_arguments(self, parser):
        """Add user code argument."""
        parser.add_argument(
            "--code",
            type=str,
            help="The code of the user to update. If not provided, all users will be updated.",
        )

    def handle(self, *args, **kwargs):
        """Main command handler."""
        empId = kwargs.get("code")
        api = settings.WELCOMEAPI
        tokenjson = {"apitype": "accesstoken"}
        tokenData = requests.post(url=api, json=tokenjson, timeout=10)
        token = tokenData.json()["token"]
        resjson = {"apitype": "details", "username": empId}
        headers = {"Authorization": f"Bearer {token}"}
        resData = requests.post(url=api, json=resjson, headers=headers, timeout=10)
        Response = resData.json()
        Response["image"] = ""
        self.stdout.write(self.style.SUCCESS(json.dumps(Response, indent=4)))
