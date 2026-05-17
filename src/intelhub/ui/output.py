#!/usr/bin/env python3
"""
IntelHub Output Formatter - Format scan results for display

Supports multiple output formats: table, JSON, CSV, HTML.
"""

import json
import csv
import io
import sys


class OutputFormatter:
    """Format and display scan results in various formats."""

    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
    }

    def _color(self, text, color):
        """Apply terminal color to text."""
        if not sys.stdout.isatty():
            return text
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"

    def format_results(self, results, target_info, output_format='table'):
        """
        Format and display scan results.

        Args:
            results: Dict of collector results
            target_info: Target information dict
            output_format: Output format (table, json, csv, html)
        """
        if output_format == 'json':
            self._format_json(results, target_info)
        elif output_format == 'csv':
            self._format_csv(results, target_info)
        elif output_format == 'html':
            self._format_html(results, target_info)
        else:
            self._format_table(results, target_info)

    def _format_table(self, results, target_info):
        """Format results as a terminal table."""
        print(f"\n  {self._color('═══ Scan Results ═══', 'cyan')}")
        print(f"  Target: {self._color(target_info['display'], 'bold')}")
        print(f"  Type:   {target_info['type'].upper()}")
        print()

        for collector_name, result in results.items():
            status = result.get('status', 'unknown')

            if status == 'success':
                status_icon = self._color('✓', 'green')
                data = result.get('data', {})

                # Print collector header
                print(f"  {status_icon} {self._color(collector_name.upper(), 'bold')}")
                print(f"  {'─' * 60}")

                # Print key findings
                self._print_data_summary(collector_name, data)

            elif status == 'error':
                status_icon = self._color('✗', 'red')
                error = result.get('error', 'Unknown error')
                print(f"  {status_icon} {self._color(collector_name.upper(), 'bold')}")
                print(f"    Error: {self._color(error, 'red')}")

            elif status == 'timeout':
                status_icon = self._color('⏱', 'yellow')
                print(f"  {status_icon} {self._color(collector_name.upper(), 'bold')}")
                print(f"    Timeout: Collector took too long")

            elapsed = result.get('elapsed', 0)
            print(f"    Time: {elapsed}s")
            print()

    def _print_data_summary(self, collector_name, data):
        """Print a summary of collector data."""
        if not data:
            print(f"    No data collected")
            return

        if collector_name == 'dns_resolver':
            records = data.get('records', {})
            for rtype, entries in records.items():
                if entries:
                    for entry in entries[:3]:
                        if isinstance(entry, dict):
                            addr = entry.get('address', entry.get('target', entry.get('text', '')))
                            print(f"    {rtype:<6} {addr}")
                        else:
                            print(f"    {rtype:<6} {entry}")
                    if len(entries) > 3:
                        print(f"    ... and {len(entries) - 3} more")

        elif collector_name == 'http_headers':
            server = data.get('server', 'N/A')
            tech = data.get('technology', [])
            security = data.get('security_analysis', {})
            print(f"    Server: {server}")
            if tech:
                print(f"    Technology: {', '.join(tech[:5])}")
            score = security.get('percentage', 0)
            color = 'green' if score >= 70 else 'yellow' if score >= 40 else 'red'
            print(f"    Security Score: {self._color(f'{score}%', color)}")

        elif collector_name == 'ssl_certificate':
            protocol = data.get('protocol_version', 'N/A')
            issuer = data.get('issuer', {})
            org = issuer.get('organizationName', 'N/A')
            validity = data.get('validity', {})
            days = validity.get('days_remaining', 'N/A')
            score = data.get('score', 'N/A')
            print(f"    Protocol: {protocol}")
            print(f"    Issuer: {org}")
            print(f"    Days Remaining: {days}")
            print(f"    Score: {score}/100")

        elif collector_name == 'tech_detect':
            techs = data.get('technologies', [])
            for tech in techs[:10]:
                print(f"    • {tech}")

        elif collector_name == 'port_scanner':
            open_ports = data.get('open_ports', [])
            for p in open_ports[:10]:
                print(f"    Port {p['port']:<6} {p['state']:<8} {p['service']}")
            if len(open_ports) > 10:
                print(f"    ... {len(open_ports) - 10} more open ports")

        elif collector_name == 'subdomain_enum':
            subs = data.get('subdomains', [])
            for s in subs[:10]:
                print(f"    {s['subdomain']:<30} {s['ip']}")
            if len(subs) > 10:
                print(f"    ... {len(subs) - 10} more subdomains")

        elif collector_name == 'ip_geolocation':
            print(f"    Region: {data.get('region', 'N/A')}")
            print(f"    Provider: {data.get('provider', 'N/A')}")
            print(f"    Reverse DNS: {data.get('reverse_dns', 'N/A')}")

        elif collector_name == 'email_harvest':
            emails = data.get('emails', [])
            for email in emails[:10]:
                print(f"    {email}")
            if len(emails) > 10:
                print(f"    ... {len(emails) - 10} more emails")

        elif collector_name == 'social_links':
            profiles = data.get('profiles', [])
            for p in profiles[:10]:
                verified = '✓' if p.get('verified') else '?'
                print(f"    {verified} {p['platform']:<15} {p['url']}")

        elif collector_name == 'whois_lookup':
            registrar = data.get('registrar', 'N/A')
            created = data.get('creation_date', 'N/A')
            expires = data.get('expiration_date', 'N/A')
            print(f"    Registrar: {registrar}")
            print(f"    Created: {created}")
            print(f"    Expires: {expires}")
            ns = data.get('name_servers', [])
            if ns:
                print(f"    Name Servers: {', '.join(ns[:3])}")

        else:
            # Generic display
            for key, value in list(data.items())[:5]:
                if isinstance(value, (str, int, float, bool)):
                    print(f"    {key}: {value}")

    def _format_json(self, results, target_info):
        """Format results as JSON."""
        output = {
            'target': target_info,
            'results': results,
        }
        print(json.dumps(output, indent=2, ensure_ascii=False, default=str))

    def _format_csv(self, results, target_info):
        """Format results as CSV."""
        writer = csv.writer(sys.stdout)
        writer.writerow(['Collector', 'Status', 'Key', 'Value'])

        for collector_name, result in results.items():
            status = result.get('status', 'unknown')
            data = result.get('data', {})

            if isinstance(data, dict):
                for key, value in data.items():
                    if isinstance(value, (str, int, float, bool)):
                        writer.writerow([collector_name, status, key, value])
            else:
                writer.writerow([collector_name, status, '', str(data)])

    def _format_html(self, results, target_info):
        """Format results as HTML."""
        html = f"""<!DOCTYPE html>
<html>
<head><title>IntelHub Results - {target_info['display']}</title>
<style>
body {{ font-family: monospace; padding: 20px; background: #1a1a2e; color: #eee; }}
.collector {{ margin: 20px 0; padding: 15px; background: #16213e; border-radius: 8px; }}
h2 {{ color: #0f3460; border-bottom: 1px solid #333; }}
.success {{ color: #4ecca3; }} .error {{ color: #e74c3c; }}
</style></head>
<body>
<h1>IntelHub Scan Results</h1>
<p>Target: <strong>{target_info['display']}</strong> | Type: {target_info['type']}</p>
"""
        for name, result in results.items():
            status = result.get('status', 'unknown')
            cls = 'success' if status == 'success' else 'error'
            data = result.get('data', {})
            html += f'<div class="collector"><h2 class="{cls}">{name}</h2>'
            if isinstance(data, dict):
                html += '<pre>' + json.dumps(data, indent=2, default=str) + '</pre>'
            html += '</div>'

        html += '</body></html>'
        print(html)
