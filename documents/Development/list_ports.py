"""List available serial ports."""

# pylint: disable=E0401

import serial.tools.list_ports


def list_serial_ports():
    """List and print available serial ports."""
    ports = serial.tools.list_ports.comports()
    available_ports = [port.device for port in ports]
    if available_ports:
        print("Available serial ports:")
        for port in available_ports:
            print(f"- {port}")
    else:
        print("No serial ports found.")
    return available_ports


if __name__ == "__main__":
    list_serial_ports()
