"""ExtraModels module for Shopfloor app."""

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class QmsLogs(models.Model):
    """Represents logs for the Quality Management System."""

    timestamp = models.DateTimeField(auto_now_add=True, editable=False)
    ip = models.GenericIPAddressField(editable=False)
    user = models.ForeignKey(
        User, on_delete=models.DO_NOTHING, editable=False, null=True
    )
    path = models.URLField(null=True)
    level = models.CharField(max_length=2, editable=False)
    message = models.TextField(editable=False)

    class Meta:
        """Meta options for QmsLogs model."""

        verbose_name = "Qms Log"
        verbose_name_plural = "Qms Logs"

    @classmethod
    def log(cls, request, level, message):
        """Create a new QmsLogs entry from a request, log level, and message."""
        ip_add = request.META.get("HTTP_X_FORWARDED_FOR", "") or request.META.get(
            "REMOTE_ADDR", ""
        )
        user = request.user if request.user.is_authenticated else None
        path = request.build_absolute_uri(request.path)

        cls.objects.create(
            ip=ip_add,
            user=user,
            path=path,
            level=level,
            message=message,
        )


class TimeStampedModel(models.Model):
    """Abstract base class that provides timestamp fields."""

    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        """Meta options for TimeStampedModel (abstract base class)."""

        abstract = True


from Shopfloor.models.ProjectModels import SapPlant


class SampleOutput(models.Model):
    """Represents a sample output with a response and client IP address."""

    data_resp = models.CharField(max_length=20)
    client_ip = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        """Return a string representation of the sample output."""
        return f"{self.data_resp}"


class SampleRs232(models.Model):
    """Represents a sample output with a response and client IP address."""

    data_resp = models.JSONField(default=list)
    client_ip = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return (
            ", ".join(self.data_resp)
            if isinstance(self.data_resp, list)
            else str(self.data_resp)
        )


class DeviceConfig(models.Model):
    """Represents the configuration of a device."""

    plant = models.ForeignKey(SapPlant, on_delete=models.CASCADE, blank=True, null=True)
    hostname = models.CharField(max_length=255)
    port = models.PositiveIntegerField(default=22)
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    command = models.TextField()
    status = models.CharField(max_length=30, blank=True, null=True)

    def __str__(self):
        """Return a string representation of the device configuration."""
        return f"{self.hostname}:{self.port} - {self.username}"


class BackgroundProcess(models.Model):
    """Represents the state of a background process."""

    plant = models.ForeignKey(SapPlant, on_delete=models.CASCADE, blank=True, null=True)
    client_ip = models.GenericIPAddressField(null=True, blank=True)
    is_running = models.BooleanField(default=False)
    force_stop = models.BooleanField(default=False)

    def __str__(self):
        """Return a string representation of the background process state."""
        return (
            f"Process {'Running' if self.is_running else 'Stopped'}, "
            f"Force Stop {'On' if self.force_stop else 'Off'}"
        )


class SSHLog(models.Model):
    """Represents logs for SSH operations."""

    timestamp = models.DateTimeField(auto_now_add=True)
    hostname = models.CharField(max_length=255)
    command = models.TextField()
    stdout = models.TextField(blank=True, null=True)
    stderr = models.TextField(blank=True, null=True)

    def __str__(self):
        """Return a string representation of the SSH log entry."""
        return f"Log from {self.hostname} at {self.timestamp}"


class CommonFolderLogs(models.Model):
    """Represents logs for common folder operations."""

    folder_name = models.CharField(max_length=255)
    file_name = models.CharField(max_length=255)
    file_path = models.TextField(help_text="Full path of the processed file in SMB.")
    status = models.CharField(max_length=50, default="Pending")
    message = models.TextField(blank=True, null=True)
    error_details = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now=True)
    moved = models.BooleanField(default=False)
    deleted = models.BooleanField(default=False)

    def __str__(self):
        """Return a string representation of the common folder log entry."""
        return f"{self.file_name} - {self.status} ({self.timestamp})"


class MultigaugeData(models.Model):
    """Represents data from a multigauge device."""

    client_ip = models.GenericIPAddressField(null=True, blank=True)
    data = models.JSONField(default=list)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return a string representation of the multigauge data entry."""
        return f"Data from {self.client_ip} at {self.timestamp}"
