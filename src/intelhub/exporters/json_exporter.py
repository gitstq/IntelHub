#!/usr/bin/env python3
"""
IntelHub JSON Exporter - Export results to JSON format
"""

import json
import os
from datetime import datetime


class JsonExporter:
    """Export scan results to JSON format."""

    def export(self, results, target, title, timestamp, output_dir):
        """Export results to JSON file."""
        os.makedirs(output_dir, exist_ok=True)

        safe_target = target['display'].replace('.', '_').replace(':', '_')
        filename = f"{safe_target}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(output_dir, filename)

        data = {
            'report': {
                'title': title,
                'timestamp': timestamp,
                'generator': 'IntelHub v1.0.0',
                'format': 'json',
            },
            'target': target,
            'results': results,
            'summary': self._generate_summary(results),
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        return filepath

    def _generate_summary(self, results):
        """Generate a summary of results."""
        summary = {
            'total_collectors': len(results),
            'successful': 0,
            'failed': 0,
            'collectors': [],
        }

        for name, result in results.items():
            status = result.get('status', 'unknown')
            if status == 'success':
                summary['successful'] += 1
            else:
                summary['failed'] += 1
            summary['collectors'].append({
                'name': name,
                'status': status,
            })

        return summary
