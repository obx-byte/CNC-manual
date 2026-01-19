"""
ApiViews module provides API endpoints for handling sample output data submissions.

This module includes views for processing POST requests, extracting numeric data from input strings,
determining client IP addresses, and saving results using serializers.
"""

import re

from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from ...serializers import (
    MultiGaugeSerializer,
    SampleOutputSerializer,
    SampleRs232Serializer,
)


@api_view(["POST"])
def create_sample_output(request):
    """Handle POST request to create a SampleOutput entry from the provided data"""
    data = request.data.get("data_resp", "")
    print("data :", data)
    pattern = r"\+\s*(\d+\.\d+)"

    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        client_ip = x_forwarded_for.split(",")[0]
    else:
        client_ip = request.META.get("REMOTE_ADDR")

    matches = re.findall(pattern, data)

    if len(matches) == 1:
        extracted_data = matches[0]
    elif len(matches) > 1:
        extracted_data = ", ".join(matches)
    else:
        extracted_data = data

    serializer = SampleOutputSerializer(
        data={"data_resp": extracted_data, "client_ip": client_ip}
    )
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def create_rs232_output(request):
    """
    Accepts and processes RS232 data.
    Example inputs:
        {"data_resp": ["TEMP:45", "VOLT:+3.3", "AA028.0547"]}
        {"data_resp": "TEMP:45,VOLT:+3.3,AA028.0547"}
    """
    raw = request.data.get("data_resp")
    print("data :", raw)

    if raw is None:
        return Response(
            {"detail": "data_resp is required."}, status=status.HTTP_400_BAD_REQUEST
        )

    if isinstance(raw, str):
        processed = [s.strip() for s in raw.split(",") if s.strip()]
    elif isinstance(raw, list):
        processed = raw
    else:
        return Response(
            {"detail": "data_resp must be a list or a string."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Extract and normalize numeric values
    numeric_values = []
    for item in processed:
        # Match "+018.0070" or "+ 018.0070"
        numeric_values += re.findall(r"\+\s*0*(\d+\.\d+)", item)

        # Match AA028.0547 → extract 28.0547
        numeric_values += re.findall(r"[A-Z]{2}0*(\d+\.\d+)", item)

        # Match raw numeric values like "018.0070"
        numeric_values += re.findall(r"\b0*(\d+\.\d+)\b", item)

    # Convert to float and format
    float_values = [float(val) for val in numeric_values]
    formatted_values = [f"{val:.3f}" for val in float_values]

    # Determine highest value
    highest_value = f"{max(float_values):.3f}" if float_values else None

    # Get client IP
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    client_ip = (
        x_forwarded_for.split(",")[0]
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR")
    )

    # Save
    serializer = SampleRs232Serializer(
        data={"data_resp": formatted_values, "client_ip": client_ip},
        context={"request": request},
    )
    if serializer.is_valid():
        instance = serializer.save()
        return Response(
            {
                "created": True,
                "data_resp": instance.data_resp,
                "highest_value": highest_value,
            },
            status=status.HTTP_201_CREATED,
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(["POST"])
def createMultigaugeOutput(request):
    """Handle POST request to create a MultiGaugeData entry from the provided data."""
    raw = request.data.get("data_resp")

    if raw is None:
        return Response(
            {"detail": "data_resp is required."}, status=status.HTTP_400_BAD_REQUEST
        )

    # Normalize to list of strings
    if isinstance(raw, str):
        processed = [s.strip() for s in raw.split(",") if s.strip()]
    elif isinstance(raw, list):
        processed = raw
    else:
        return Response(
            {"detail": "data_resp must be a list or a string."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Get client IP
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    client_ip = (
        x_forwarded_for.split(",")[0]
        if x_forwarded_for
        else request.META.get("REMOTE_ADDR")
    )

    # Serialize & save
    serializer = MultiGaugeSerializer(
        data={
            "data": processed,  # ✅ match serializer field name
            "client_ip": client_ip,
        }
    )

    if serializer.is_valid():
        instance = serializer.save()
        return Response(
            {"created": True, "data": instance.data},
            status=status.HTTP_201_CREATED,
        )

    return Response(
        {"detail": "Invalid data.", "errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )
