#!/usr/bin/env python3
"""
IntelHub Scan Command - Core scanning functionality

Handles target parsing, collector orchestration, and result aggregation.
"""

import argparse
import sys
import time
import json
import os
from datetime import datetime

from intelhub.core.engine import ScanEngine
from intelhub.core.target import TargetParser
from intelhub.core.config import ConfigManager
from intelhub.ui.banner import print_banner
from intelhub.ui.progress import ProgressBar
from intelhub.ui.output import OutputFormatter


def run_scan(args):
    """Execute OSINT scan on a target."""
    parser = argparse.ArgumentParser(
        prog='intelhub scan',
        description='Scan a target for OSINT intelligence gathering'
    )
    parser.add_argument('target', help='Target to scan (domain, IP, or URL)')
    parser.add_argument('--type', '-t', choices=['auto', 'domain', 'ip', 'url'],
                        default='auto', help='Target type (default: auto-detect)')
    parser.add_argument('--output', '-o', choices=['table', 'json', 'csv', 'html'],
                        default='table', help='Output format (default: table)')
    parser.add_argument('--deep', '-d', action='store_true',
                        help='Enable deep scan mode (more thorough, slower)')
    parser.add_argument('--collectors', '-c', nargs='+',
                        help='Specific collectors to run (default: all enabled)')
    parser.add_argument('--timeout', type=int, default=30,
                        help='Per-collector timeout in seconds (default: 30)')
    parser.add_argument('--quiet', '-q', action='store_true',
                        help='Suppress progress output')
    parser.add_argument('--save', '-s', action='store_true',
                        help='Save results to history')

    parsed = parser.parse_args(args)

    print_banner()

    # Parse target
    target_parser = TargetParser()
    try:
        target_info = target_parser.parse(parsed.target, parsed.type)
    except ValueError as e:
        print(f"  [ERROR] Invalid target: {e}")
        sys.exit(1)

    print(f"\n  Target: {target_info['display']}")
    print(f"  Type:   {target_info['type'].upper()}")
    print(f"  Mode:   {'DEEP' if parsed.deep else 'STANDARD'}")
    print(f"  Time:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Load config
    config = ConfigManager()

    # Initialize engine
    engine = ScanEngine(config=config, timeout=parsed.timeout, deep=parsed.deep)

    # Get enabled collectors
    if parsed.collectors:
        collectors = parsed.collectors
    else:
        collectors = config.get_enabled_collectors()

    if not collectors:
        print("  [WARN] No collectors enabled. Use 'intelhub modules' to manage.")
        sys.exit(0)

    # Run scan
    if not parsed.quiet:
        print(f"  Running {len(collectors)} collectors...\n")

    results = {}
    total = len(collectors)

    for i, collector_name in enumerate(collectors):
        if not parsed.quiet:
            ProgressBar.draw(i, total, collector_name)

        start = time.time()
        try:
            result = engine.run_collector(collector_name, target_info)
            elapsed = time.time() - start
            results[collector_name] = {
                'status': 'success',
                'data': result,
                'elapsed': round(elapsed, 2)
            }
        except Exception as e:
            elapsed = time.time() - start
            results[collector_name] = {
                'status': 'error',
                'error': str(e),
                'elapsed': round(elapsed, 2)
            }

    if not parsed.quiet:
        ProgressBar.draw(total, total, 'Complete')
        print()

    # Format output
    formatter = OutputFormatter()
    formatter.format_results(results, target_info, parsed.output)

    # Save to history
    if parsed.save:
        history_dir = config.get('history_dir')
        os.makedirs(history_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_target = target_info['display'].replace('.', '_').replace(':', '_')
        history_file = os.path.join(history_dir, f"{safe_target}_{timestamp}.json")

        history_entry = {
            'timestamp': datetime.now().isoformat(),
            'target': target_info,
            'mode': 'deep' if parsed.deep else 'standard',
            'results': results
        }

        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(history_entry, f, indent=2, ensure_ascii=False, default=str)

        if not parsed.quiet:
            print(f"  Results saved to: {history_file}")

    # Summary
    success_count = sum(1 for r in results.values() if r['status'] == 'success')
    error_count = sum(1 for r in results.values() if r['status'] == 'error')
    total_time = sum(r['elapsed'] for r in results.values())

    print(f"\n  Summary: {success_count} succeeded, {error_count} failed, "
          f"{total_time:.1f}s total")
