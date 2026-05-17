#!/usr/bin/env python3
"""
IntelHub Modules Command - List and manage collector modules
"""

import argparse
import sys

from intelhub.core.registry import CollectorRegistry
from intelhub.core.config import ConfigManager
from intelhub.ui.output import OutputFormatter


def run_modules(args):
    """List and manage collector modules."""
    parser = argparse.ArgumentParser(
        prog='intelhub modules',
        description='List and manage collector modules'
    )
    parser.add_argument('--list', '-l', action='store_true',
                        help='List all available modules')
    parser.add_argument('--enable', '-e', metavar='NAME',
                        help='Enable a module')
    parser.add_argument('--disable', '-d', metavar='NAME',
                        help='Disable a module')
    parser.add_argument('--info', '-i', metavar='NAME',
                        help='Show detailed module info')

    parsed = parser.parse_args(args)

    registry = CollectorRegistry()
    config = ConfigManager()

    if parsed.enable:
        available = registry.get_all_names()
        if parsed.enable not in available:
            print(f"  [ERROR] Unknown module: {parsed.enable}")
            print(f"  Available: {', '.join(available)}")
            sys.exit(1)
        config.enable_collector(parsed.enable)
        print(f"  Enabled module: {parsed.enable}")
        return

    if parsed.disable:
        config.disable_collector(parsed.disable)
        print(f"  Disabled module: {parsed.disable}")
        return

    if parsed.info:
        collector = registry.get(parsed.info)
        if not collector:
            print(f"  [ERROR] Unknown module: {parsed.info}")
            sys.exit(1)
        info = collector.get_info()
        print(f"\n  Module: {info['name']}")
        print(f"  Description: {info['description']}")
        print(f"  Version: {info['version']}")
        print(f"  Author: {info['author']}")
        print(f"  Target Types: {', '.join(info['target_types'])}")
        print(f"  Tags: {', '.join(info.get('tags', []))}")
        enabled = config.is_collector_enabled(parsed.info)
        print(f"  Status: {'ENABLED' if enabled else 'DISABLED'}")
        print()
        return

    # Default: list all modules
    collectors = registry.get_all()
    enabled_list = config.get_enabled_collectors()

    print(f"\n  Available Collector Modules ({len(collectors)}):\n")
    print(f"  {'Name':<20} {'Status':<10} {'Description'}")
    print(f"  {'─'*20} {'─'*10} {'─'*50}")

    for name, collector in sorted(collectors.items()):
        info = collector.get_info()
        status = 'ON' if name in enabled_list else 'OFF'
        desc = info['description'][:48]
        print(f"  {name:<20} {status:<10} {desc}")

    print(f"\n  Total: {len(enabled_list)} enabled / {len(collectors)} available")
    print()
