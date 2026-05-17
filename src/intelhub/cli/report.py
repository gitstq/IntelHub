#!/usr/bin/env python3
"""
IntelHub Report Command - Generate comprehensive OSINT reports
"""

import argparse
import sys
import json
import os
from datetime import datetime

from intelhub.core.engine import ScanEngine
from intelhub.core.target import TargetParser
from intelhub.core.config import ConfigManager
from intelhub.exporters.json_exporter import JsonExporter
from intelhub.exporters.html_exporter import HtmlExporter
from intelhub.exporters.csv_exporter import CsvExporter
from intelhub.exporters.markdown_exporter import MarkdownExporter
from intelhub.ui.banner import print_banner


def run_report(args):
    """Generate a comprehensive OSINT report."""
    parser = argparse.ArgumentParser(
        prog='intelhub report',
        description='Generate a comprehensive OSINT report'
    )
    parser.add_argument('target', help='Target to analyze')
    parser.add_argument('--format', '-f',
                        choices=['json', 'html', 'csv', 'markdown', 'all'],
                        default='markdown', help='Report format (default: markdown)')
    parser.add_argument('--output', '-o', default='./reports',
                        help='Output directory (default: ./reports)')
    parser.add_argument('--deep', '-d', action='store_true',
                        help='Enable deep scan mode')
    parser.add_argument('--title', '-t', default=None,
                        help='Custom report title')

    parsed = parser.parse_args(args)

    print_banner()
    print(f"\n  Generating report for: {parsed.target}")
    print(f"  Format: {parsed.format}")
    print(f"  Output: {parsed.output}")
    print()

    # Parse target
    target_parser = TargetParser()
    try:
        target_info = target_parser.parse(parsed.target)
    except ValueError as e:
        print(f"  [ERROR] Invalid target: {e}")
        sys.exit(1)

    # Run scan
    config = ConfigManager()
    engine = ScanEngine(config=config, deep=parsed.deep)
    collectors = config.get_enabled_collectors()

    print(f"  Running {len(collectors)} collectors...\n")

    results = {}
    for collector_name in collectors:
        try:
            result = engine.run_collector(collector_name, target_info)
            results[collector_name] = {
                'status': 'success',
                'data': result
            }
            print(f"  [OK] {collector_name}")
        except Exception as e:
            results[collector_name] = {
                'status': 'error',
                'error': str(e)
            }
            print(f"  [FAIL] {collector_name}: {e}")

    # Create output directory
    os.makedirs(parsed.output, exist_ok=True)

    # Generate report title
    title = parsed.title or f"IntelHub OSINT Report - {target_info['display']}"
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Export in requested format(s)
    exporters = {
        'json': JsonExporter(),
        'html': HtmlExporter(),
        'csv': CsvExporter(),
        'markdown': MarkdownExporter(),
    }

    formats = list(exporters.keys()) if parsed.format == 'all' else [parsed.format]

    for fmt in formats:
        exporter = exporters[fmt]
        filename = exporter.export(
            results=results,
            target=target_info,
            title=title,
            timestamp=timestamp,
            output_dir=parsed.output
        )
        print(f"  [SAVED] {filename}")

    print(f"\n  Report generation complete!")
    print(f"  Output directory: {os.path.abspath(parsed.output)}")
