"""Simple script to print OK every 2 seconds."""

import time
import sys

while True:
    print("OK")
    sys.stdout.flush()
    time.sleep(2)
