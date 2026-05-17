#!/usr/bin/env python3
"""
IntelHub Progress Bar - Terminal progress display
"""

import sys


class ProgressBar:
    """Simple terminal progress bar."""

    WIDTH = 40
    CHARS = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']

    @staticmethod
    def draw(current, total, label='', width=40):
        """
        Draw a progress bar.

        Args:
            current: Current progress value
            total: Total/maximum value
            label: Label text to display
            width: Bar width in characters
        """
        if total == 0:
            percent = 100
        else:
            percent = int(current / total * 100)

        filled = int(width * current / total) if total > 0 else width
        empty = width - filled

        bar = '█' * filled + '░' * empty

        # Spinner character
        spinner_idx = current % len(ProgressBar.CHARS)
        spinner = ProgressBar.CHARS[spinner_idx]

        sys.stdout.write(
            f'\r  {spinner} [{bar}] {percent:3d}% {label}'
        )
        sys.stdout.flush()

        if current >= total:
            sys.stdout.write('\r  ✓ [' + '█' * width + f'] 100% {label}\n')
            sys.stdout.flush()

    @staticmethod
    def spinner(label='', interval=0.1):
        """Simple spinning indicator (generator)."""
        import time
        idx = 0
        while True:
            char = ProgressBar.CHARS[idx % len(ProgressBar.CHARS)]
            sys.stdout.write(f'\r  {char} {label}')
            sys.stdout.flush()
            idx += 1
            time.sleep(interval)
            yield idx
