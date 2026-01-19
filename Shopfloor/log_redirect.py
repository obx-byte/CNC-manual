"""Logger that writes to both terminal and file."""

import sys


class Logger:
    """Logger that writes to both terminal and file."""

    def __init__(self, filename="runserver_output.log"):
        self.terminal = sys.stdout
        # Use 'with' for file handling and explicitly specify encoding
        self.filename = filename

    def write(self, message):
        """Write message to terminal and log file."""
        self.terminal.write(message)
        # Ensure log file is opened in 'with' to handle closing automatically
        with open(self.filename, "a", encoding="utf-8", buffering=1) as log:
            log.write(message)

    def flush(self):
        """Flush terminal and log file."""
        self.terminal.flush()


def redirect_stdout_to_file():
    """Redirect stdout and stderr to Logger."""
    logger = Logger()
    sys.stdout = logger
    sys.stderr = logger
