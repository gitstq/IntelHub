#!/usr/bin/env python3
"""
IntelHub Config Command - Manage configuration settings
"""

import argparse
import sys
import os
import json

from intelhub.core.config import ConfigManager


def run_config(args):
    """Manage configuration settings."""
    parser = argparse.ArgumentParser(
        prog='intelhub config',
        description='Manage IntelHub configuration'
    )
    parser.add_argument('--set', '-s', nargs='+', metavar='KEY=VALUE',
                        help='Set configuration values')
    parser.add_argument('--show', action='store_true',
                        help='Show current configuration')
    parser.add_argument('--reset', action='store_true',
                        help='Reset configuration to defaults')
    parser.add_argument('--path', action='store_true',
                        help='Show configuration file path')

    parsed = parser.parse_args(args)

    config = ConfigManager()

    if parsed.path:
        print(f"  Config file: {config.config_path}")
        return

    if parsed.reset:
        confirm = input("  Reset configuration to defaults? [y/N] ")
        if confirm.lower() == 'y':
            config.reset()
            print("  Configuration reset to defaults.")
        return

    if parsed.set:
        for item in parsed.set:
            if '=' not in item:
                print(f"  [ERROR] Invalid format: {item}. Use KEY=VALUE")
                continue
            key, value = item.split('=', 1)
            try:
                # Try to parse as JSON for complex types
                parsed_value = json.loads(value)
            except (json.JSONDecodeError, ValueError):
                parsed_value = value
            config.set(key.strip(), parsed_value)
            print(f"  Set {key.strip()} = {parsed_value}")
        return

    if parsed.show:
        settings = config.get_all()
        print("\n  Current Configuration:\n")
        for key, value in sorted(settings.items()):
            if isinstance(value, (list, dict)):
                value_str = json.dumps(value, ensure_ascii=False)
            else:
                value_str = str(value)
            print(f"    {key:<30} = {value_str}")
        print()
        return

    parser.print_help()
