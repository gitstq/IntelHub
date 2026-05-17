#!/usr/bin/env python3
"""
IntelHub CSV Exporter - Export results to CSV format
"""

import csv
import os
from datetime import datetime


class CsvExporter:
    """Export scan results to CSV format."""

    def export(self, results, target, title, timestamp, output_dir):
        """Export results to CSV file."""
        os.makedirs(output_dir, exist_ok=True)

        safe_target = target['display'].replace('.', '_').replace(':', '_')
        filename = f"{safe_target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                'Report Title', 'Timestamp', 'Target', 'Target Type',
                'Collector', 'Status', 'Key', 'Value'
            ])

            # Data rows
            for collector_name, result in results.items():
                status = result.get('status', 'unknown')
                data = result.get('data', {})

                if isinstance(data, dict):
                    for key, value in data.items():
                        if isinstance(value, (str, int, float, bool)):
                            writer.writerow([
                                title, timestamp, target['display'],
                                target['type'], collector_name, status,
                                key, value
                            ])
                        elif isinstance(value, list):
                            for item in value[:10]:
                                if isinstance(item, dict):
                                    writer.writerow([
                                        title, timestamp, target['display'],
                                        target['type'], collector_name, status,
                                        f"{key}[{item.get('type', '')}]",
                                        item.get('address', item.get('target',
                                               item.get('text', str(item))))
                                    ])
                                else:
                                    writer.writerow([
                                        title, timestamp, target['display'],
                                        target['type'], collector_name, status,
                                        key, str(item)
                                    ])
                else:
                    writer.writerow([
                        title, timestamp, target['display'],
                        target['type'], collector_name, status,
                        '', str(data) if data else ''
                    ])

        return filepath
