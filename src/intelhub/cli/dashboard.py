#!/usr/bin/env python3
"""
IntelHub Dashboard Command - Interactive TUI Dashboard
"""

import argparse
import sys
import time
import signal
import os

from intelhub.ui.banner import print_banner
from intelhub.ui.dashboard import Dashboard


def run_dashboard(args):
    """Launch the interactive TUI dashboard."""
    parser = argparse.ArgumentParser(
        prog='intelhub dashboard',
        description='Launch the interactive TUI dashboard'
    )
    parser.add_argument('--refresh', '-r', type=int, default=0,
                        help='Auto-refresh interval in seconds (0=manual)')
    parser.add_argument('--theme', choices=['dark', 'light', 'auto'],
                        default='auto', help='Dashboard theme')

    parsed = parser.parse_args(args)

    # Check terminal compatibility
    if not sys.stdout.isatty():
        print("  [ERROR] Dashboard requires an interactive terminal.")
        print("  Use 'intelhub scan' for non-interactive usage.")
        sys.exit(1)

    print_banner()

    dashboard = Dashboard(theme=parsed.theme)

    # Handle graceful shutdown
    def signal_handler(sig, frame):
        dashboard.cleanup()
        print("\n  Dashboard closed.")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    try:
        dashboard.run(auto_refresh=parsed.refresh)
    except Exception as e:
        dashboard.cleanup()
        print(f"\n  [ERROR] Dashboard error: {e}")
        sys.exit(1)
