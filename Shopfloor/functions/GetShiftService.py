"""GetShiftService utility to determine the shift based on timestamp or current time."""

from datetime import datetime

from django.utils import timezone


# pylint: disable=W0613
def get_shift(instance, timestamp=None):
    """Determine shift based on timestamp or current time."""
    # 'instance' is unused, consider removing it if possible
    if timestamp:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.get_current_timezone())
    else:
        dt = timezone.now().astimezone()

    first_shift_start = dt.replace(hour=8, minute=0, second=0, microsecond=0)
    first_shift_end = dt.replace(hour=16, minute=30, second=0, microsecond=0)
    second_shift_start = dt.replace(hour=16, minute=31, second=0, microsecond=0)
    second_shift_end = dt.replace(hour=1, minute=0, second=0, microsecond=0)

    if first_shift_start <= dt < first_shift_end:
        return "I"
    # Removed 'elif' after return for cleaner code
    if second_shift_start <= dt or dt < second_shift_end:
        return "II"
    return "III"
