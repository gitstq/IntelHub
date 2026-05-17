#!/usr/bin/env python3
"""
IntelHub Target Parser - Parse and validate scan targets

Supports parsing of:
- Domain names (example.com, sub.example.com)
- IPv4 addresses (192.168.1.1)
- IPv6 addresses (2001:db8::1)
- URLs (https://example.com/path)
- IP ranges/CIDR (192.168.1.0/24)
"""

import re
import socket
import ipaddress
from urllib.parse import urlparse


class TargetParser:
    """
    Parse and validate various target types for OSINT scanning.

    Automatically detects target type and normalizes input.
    """

    # Regex patterns
    DOMAIN_PATTERN = re.compile(
        r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)'
        r'+[a-zA-Z]{2,}$'
    )
    IPV4_PATTERN = re.compile(
        r'^(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)$'
    )
    URL_PATTERN = re.compile(
        r'^https?://'
    )
    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    )

    def parse(self, target, target_type='auto'):
        """
        Parse a target string and return structured target information.

        Args:
            target: Target string (domain, IP, URL, etc.)
            target_type: Explicit type override ('auto', 'domain', 'ip', 'url')

        Returns:
            dict: Target information with keys:
                - display: Human-readable target string
                - type: Detected target type
                - value: Normalized target value
                - metadata: Additional metadata

        Raises:
            ValueError: If target is invalid or cannot be parsed
        """
        target = target.strip()

        if not target:
            raise ValueError("Target cannot be empty")

        if target_type != 'auto':
            parser_map = {
                'domain': self._parse_domain,
                'ip': self._parse_ip,
                'url': self._parse_url,
            }
            if target_type in parser_map:
                return parser_map[target_type](target)

        # Auto-detect type
        if self.URL_PATTERN.match(target):
            return self._parse_url(target)
        elif self.EMAIL_PATTERN.match(target):
            return self._parse_email(target)
        elif self._looks_like_cidr(target):
            return self._parse_cidr(target)
        elif self._looks_like_ipv6(target):
            return self._parse_ipv6(target)
        elif self.IPV4_PATTERN.match(target):
            return self._parse_ip(target)
        elif self.DOMAIN_PATTERN.match(target):
            return self._parse_domain(target)
        else:
            # Try as domain with common fixes
            cleaned = target.rstrip('/')
            if self.DOMAIN_PATTERN.match(cleaned):
                return self._parse_domain(cleaned)
            raise ValueError(
                f"Cannot determine target type for: {target}\n"
                f"Supported formats: domain, IP, URL, CIDR, email"
            )

    def _parse_domain(self, target):
        """Parse a domain name target."""
        target = target.lower().strip('/')

        if not self.DOMAIN_PATTERN.match(target):
            raise ValueError(f"Invalid domain: {target}")

        parts = target.split('.')
        tld = parts[-1]
        sld = parts[-2] if len(parts) > 1 else ''
        subdomain = '.'.join(parts[:-2]) if len(parts) > 2 else ''

        return {
            'display': target,
            'type': 'domain',
            'value': target,
            'metadata': {
                'tld': tld,
                'sld': sld,
                'subdomain': subdomain,
                'is_subdomain': bool(subdomain),
                'root_domain': f"{sld}.{tld}" if sld else target,
            }
        }

    def _parse_ip(self, target):
        """Parse an IPv4 address target."""
        target = target.strip()

        if not self.IPV4_PATTERN.match(target):
            raise ValueError(f"Invalid IPv4 address: {target}")

        try:
            ip_obj = ipaddress.IPv4Address(target)
        except ValueError:
            raise ValueError(f"Invalid IPv4 address: {target}")

        # Try reverse DNS
        reverse_dns = ''
        try:
            reverse_dns = socket.gethostbyaddr(str(ip_obj))[0]
        except (socket.herror, socket.gaierror, OSError):
            pass

        return {
            'display': target,
            'type': 'ip',
            'value': str(ip_obj),
            'metadata': {
                'version': 4,
                'is_private': ip_obj.is_private,
                'is_loopback': ip_obj.is_loopback,
                'is_reserved': ip_obj.is_reserved,
                'reverse_dns': reverse_dns,
                'packed': ip_obj.packed,
            }
        }

    def _parse_ipv6(self, target):
        """Parse an IPv6 address target."""
        target = target.strip()

        try:
            ip_obj = ipaddress.IPv6Address(target)
        except ValueError:
            raise ValueError(f"Invalid IPv6 address: {target}")

        return {
            'display': target,
            'type': 'ip',
            'value': str(ip_obj),
            'metadata': {
                'version': 6,
                'is_private': ip_obj.is_private,
                'is_loopback': ip_obj.is_loopback,
                'is_reserved': ip_obj.is_reserved,
                'compressed': ip_obj.compressed,
            }
        }

    def _parse_url(self, target):
        """Parse a URL target."""
        target = target.strip()

        if not target.startswith(('http://', 'https://')):
            target = 'https://' + target

        try:
            parsed = urlparse(target)
        except Exception:
            raise ValueError(f"Invalid URL: {target}")

        if not parsed.hostname:
            raise ValueError(f"Invalid URL (no hostname): {target}")

        hostname = parsed.hostname.lower()
        port = parsed.port or (443 if parsed.scheme == 'https' else 80)
        path = parsed.path or '/'

        return {
            'display': target,
            'type': 'url',
            'value': target,
            'metadata': {
                'scheme': parsed.scheme,
                'hostname': hostname,
                'port': port,
                'path': path,
                'query': parsed.query,
                'fragment': parsed.fragment,
                'is_https': parsed.scheme == 'https',
            }
        }

    def _parse_email(self, target):
        """Parse an email target."""
        target = target.strip().lower()

        if not self.EMAIL_PATTERN.match(target):
            raise ValueError(f"Invalid email: {target}")

        local, domain = target.split('@', 1)

        return {
            'display': target,
            'type': 'email',
            'value': target,
            'metadata': {
                'local_part': local,
                'domain': domain,
            }
        }

    def _parse_cidr(self, target):
        """Parse a CIDR notation target."""
        target = target.strip()

        try:
            network = ipaddress.ip_network(target, strict=False)
        except ValueError:
            raise ValueError(f"Invalid CIDR notation: {target}")

        return {
            'display': target,
            'type': 'cidr',
            'value': str(network),
            'metadata': {
                'version': network.version,
                'network_address': str(network.network_address),
                'broadcast_address': str(network.broadcast_address) if network.version == 4 else '',
                'num_addresses': network.num_addresses,
                'prefixlen': network.prefixlen,
                'netmask': str(network.netmask),
            }
        }

    def _looks_like_cidr(self, target):
        """Check if target looks like CIDR notation."""
        return '/' in target and not target.startswith('http')

    def _looks_like_ipv6(self, target):
        """Check if target looks like an IPv6 address."""
        return ':' in target and not target.startswith('http')
