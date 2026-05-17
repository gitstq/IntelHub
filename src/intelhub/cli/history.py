#!/usr/bin/env python3
"""
IntelHub History Command - View and manage scan history
"""

import argparse
import sys
import os
import json
import glob
from datetime import datetime

from intelhub.core.config import ConfigManager
from intelhub.ui.output import OutputFormatter


def run_history(args):
    """View or manage scan history."""
    parser = argparse.ArgumentParser(
        prog='intelhub history',
        description='View or manage scan history'
    )
    parser.add_argument('--limit', '-n', type=int, default=20,
                        help='Number of entries to show (default: 20)')
    parser.add_argument('--clear', action='store_true',
                        help='Clear all history')
    parser.add_argument('--target', '-t', default=None,
                        help='Filter by target')
    parser.add_argument('--json', action='store_true',
                        help='Output in JSON format')

    parsed = parser.parse_args(args)

    config = ConfigManager()
    history_dir = config.get('history_dir')

    if not os.path.exists(history_dir):
        print("  No scan history found.")
        return

    if parsed.clear:
        files = glob.glob(os.path.join(history_dir, '*.json'))
        if not files:
            print("  No history to clear.")
            return

        confirm = input(f"  Clear {len(files)} history entries? [y/N] ")
        if confirm.lower() == 'y':
            for f in files:
                os.remove(f)
            print(f"  Cleared {len(files)} history entries.")
        return

    # List history
    files = sorted(glob.glob(os.path.join(history_dir, '*.json')), reverse=True)
    files = files[:parsed.limit]

    if not files:
        print("  No scan history found.")
        return

    if parsed.json:
        entries = []
        for f in files:
            with open(f, 'r', encoding='utf-8') as fh:
                entry = json.load(fh)
                entry['_file'] = f
                entries.append(entry)
        print(json.dumps(entries, indent=2, ensure_ascii=False, default=str))
    else:
        print(f"\n  Recent Scan History ({len(files)} entries):\n")
        print(f"  {'Time':<20} {'Target':<30} {'Mode':<10} {'Status'}")
        print(f"  {'─'*20} {'─'*30} {'─'*10} {'─'*20}")

        for f in files:
            try:
                with open(f, 'r', encoding='utf-8') as fh:
                    entry = json.load(fh)

                ts = entry.get('timestamp', 'N/A')[:19]
                target = entry.get('target', {}).get('display', 'N/A')[:28]
                mode = entry.get('mode', 'standard')[:8]

                results = entry.get('results', {})
                ok = sum(1 for r in results.values() if r.get('status') == 'success')
                fail = sum(1 for r in results.values() if r.get('status') == 'error')
                status = f"{ok} ok, {fail} fail"

                if parsed.target and parsed.target not in target:
                    continue

                print(f"  {ts:<20} {target:<30} {mode:<10} {status}")
            except Exception:
                print(f"  {'ERROR':<20} {os.path.basename(f):<30}")

    print()
