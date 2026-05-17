#!/usr/bin/env python3
"""
IntelHub WHOIS Lookup Collector - Domain registration information

Performs WHOIS-like lookups using available system tools and
parses registration information from public sources.
"""

import subprocess
import re
import socket
import time


class WhoisLookupCollector:
    """Domain registration information collector."""

    name = 'whois_lookup'
    description = 'Lookup domain registration and ownership information'
    target_types = ['domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['whois', 'registration', 'domain', 'ownership']

    def get_info(self):
        return {
            'name': self.name,
            'description': self.description,
            'version': self.version,
            'author': self.author,
            'target_types': self.target_types,
            'tags': self.tags,
        }

    def collect(self, target, deep=False, config=None):
        """Collect WHOIS information for the target."""
        domain = self._extract_domain(target)
        timeout = config.get('dns_timeout', 5) if config else 5

        result = {
            'domain': domain,
            'registrar': None,
            'creation_date': None,
            'expiration_date': None,
            'updated_date': None,
            'name_servers': [],
            'status': [],
            'registrant': {},
            'dnssec': False,
            'source': 'system',
        }

        # Try system whois command
        try:
            whois_data = self._run_whois(domain, timeout)
            if whois_data:
                parsed = self._parse_whois(whois_data)
                result.update(parsed)
                result['source'] = 'whois'
        except Exception:
            pass

        # Fallback: basic DNS-based info
        if not result['name_servers']:
            try:
                _, _, _, _, addrs = socket.getaddrinfo(domain, None)
                if addrs:
                    result['status'].append('active')
            except socket.gaierror:
                result['status'].append('no-resolve')

        return result

    def _extract_domain(self, target):
        """Extract domain from target."""
        if target['type'] == 'url':
            return target['metadata'].get('hostname', '')
        return target['value']

    def _run_whois(self, domain, timeout):
        """Execute whois command if available."""
        try:
            proc = subprocess.run(
                ['whois', domain],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            if proc.returncode == 0 and proc.stdout:
                return proc.stdout
        except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
            pass
        return None

    def _parse_whois(self, data):
        """Parse WHOIS response data."""
        parsed = {}

        # Common WHOIS field patterns
        patterns = {
            'registrar': [
                r'Registrar:\s*(.+)',
                r'registrar:\s*(.+)',
                r'Sponsoring Registrar:\s*(.+)',
            ],
            'creation_date': [
                r'Creation Date:\s*(.+)',
                r'Created On:\s*(.+)',
                r'Registered On:\s*(.+)',
                r'registration:\s*(.+)',
            ],
            'expiration_date': [
                r'Registry Expiry Date:\s*(.+)',
                r'Expiry Date:\s*(.+)',
                r'Expiration Date:\s*(.+)',
                r'expires:\s*(.+)',
            ],
            'updated_date': [
                r'Updated Date:\s*(.+)',
                r'Last Updated On:\s*(.+)',
                r'Modified:\s*(.+)',
            ],
        }

        for field, field_patterns in patterns.items():
            for pattern in field_patterns:
                match = re.search(pattern, data, re.IGNORECASE)
                if match:
                    parsed[field] = match.group(1).strip()
                    break

        # Name servers
        ns_matches = re.findall(
            r'Name Server:\s*(.+)', data, re.IGNORECASE
        )
        if ns_matches:
            parsed['name_servers'] = [ns.strip().lower() for ns in ns_matches]

        # Domain status
        status_matches = re.findall(
            r'Domain Status:\s*(.+?)(?:\n|$)', data, re.IGNORECASE
        )
        if status_matches:
            parsed['status'] = [s.strip() for s in status_matches]

        # DNSSEC
        if re.search(r'DNSSEC:\s*signed', data, re.IGNORECASE):
            parsed['dnssec'] = True

        # Registrant info (basic)
        registrant_patterns = {
            'organization': r'Registrant Organization:\s*(.+)',
            'country': r'Registrant Country:\s*(.+)',
            'email': r'Registrant Email:\s*(.+)',
        }

        registrant = {}
        for key, pattern in registrant_patterns.items():
            match = re.search(pattern, data, re.IGNORECASE)
            if match:
                registrant[key] = match.group(1).strip()

        if registrant:
            parsed['registrant'] = registrant

        return parsed
