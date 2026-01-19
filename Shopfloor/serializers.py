"""
This module contains serializers for the Shopfloor application, including
validation logic for specific fields.
"""

from rest_framework import serializers

from .models.ExtraModels import MultigaugeData, SampleOutput, SampleRs232


class SampleOutputSerializer(serializers.ModelSerializer):
    """Serializer for the SampleOutput model."""

    class Meta:
        model = SampleOutput
        fields = ["data_resp", "client_ip"]

    def validate_client_ip(self, value):
        """Validate the 'client_ip' field to ensure it is not 'N/A'."""
        if value == "N/A":
            raise serializers.ValidationError("Invalid IP address received.")
        return value


class SampleRs232Serializer(serializers.ModelSerializer):
    """Serializer for the SampleRs232 model."""

    class Meta:
        model = SampleRs232
        fields = ["data_resp", "client_ip"]

    def validate_client_ip(self, value):
        """Validate the 'client_ip' field to ensure it is not 'N/A'."""
        if value == "N/A":
            raise serializers.ValidationError("Invalid IP address received.")
        return value

    def validate_data_resp(self, value):
        """Ensure data_resp is a list of strings."""
        if not isinstance(value, list):
            raise serializers.ValidationError("data_resp must be a list.")
        if not all(isinstance(item, str) for item in value):
            raise serializers.ValidationError("All items in data_resp must be strings.")
        return value


class MultiGaugeSerializer(serializers.ModelSerializer):
    """Serializer for multigauge parameters."""

    class Meta:
        model = MultigaugeData
        fields = ["data", "client_ip", "timestamp"]

    def validate_client_ip(self, value):
        """Validate the 'client_ip' field to ensure it is not 'N/A'."""
        if value == "N/A":
            raise serializers.ValidationError("Invalid IP address received.")
        return value

    def validate_data(self, value):
        """Ensure data is a list of strings."""
        if not isinstance(value, list):
            raise serializers.ValidationError("data must be a list.")
        if not all(isinstance(item, str) for item in value):
            raise serializers.ValidationError("All items in data must be strings.")
        return value
