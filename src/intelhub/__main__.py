#!/usr/bin/env python3
"""
IntelHub - Lightweight Multi-Source OSINT Aggregation & Visualization CLI Engine

Usage:
    intelhub scan <target> [--type TYPE] [--output FORMAT] [--deep]
    intelhub dashboard [--refresh SECONDS]
    intelhub report <target> [--format FORMAT] [--output DIR]
    intelhub history [--limit N] [--clear]
    intelhub config [--set KEY=VALUE] [--show]
    intelhub modules [--list] [--enable NAME] [--disable NAME]
    intelhub version
    intelhub help

Options:
    -h, --help      Show this help message
    -v, --version   Show version

Commands:
    scan        Scan a target (domain, IP, or URL) for OSINT data
    dashboard   Launch the interactive TUI dashboard
    report      Generate a comprehensive OSINT report
    history     View or manage scan history
    config      Manage configuration settings
    modules     List or manage collector modules
    version     Show version information
    help        Show detailed help

Examples:
    intelhub scan example.com
    intelhub scan 192.168.1.1 --type ip --output json
    intelhub scan example.com --deep --output html
    intelhub dashboard --refresh 5
    intelhub report example.com --format pdf --output ./reports
"""

import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from intelhub.__init__ import __version__


def main():
    """Main entry point for IntelHub CLI."""
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    command = sys.argv[1].lower()

    if command in ('-h', '--help', 'help'):
        print(__doc__)
        sys.exit(0)

    if command in ('-v', '--version', 'version'):
        print(f"IntelHub v{__version__}")
        print(f"Python {sys.version.split()[0]}")
        sys.exit(0)

    if command == 'scan':
        from intelhub.cli.scan import run_scan
        run_scan(sys.argv[2:])
    elif command == 'dashboard':
        from intelhub.cli.dashboard import run_dashboard
        run_dashboard(sys.argv[2:])
    elif command == 'report':
        from intelhub.cli.report import run_report
        run_report(sys.argv[2:])
    elif command == 'history':
        from intelhub.cli.history import run_history
        run_history(sys.argv[2:])
    elif command == 'config':
        from intelhub.cli.config_cmd import run_config
        run_config(sys.argv[2:])
    elif command == 'modules':
        from intelhub.cli.modules import run_modules
        run_modules(sys.argv[2:])
    else:
        print(f"Unknown command: {command}")
        print("Run 'intelhub help' for usage information.")
        sys.exit(1)


if __name__ == '__main__':
    main()
