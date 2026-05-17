#!/usr/bin/env python3
"""
IntelHub IP Geolocation Collector - IP address geographic location

Provides geographic location estimation for IP addresses using
system-level data and built-in IP range databases.
"""

import socket
import struct
import ipaddress


class IPGeolocationCollector:
    """IP address geolocation and network information collector."""

    name = 'ip_geolocation'
    description = 'Estimate geographic location and network info for IP addresses'
    target_types = ['ip', 'domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['geolocation', 'ip', 'network', 'location']

    # Basic IP range to region mapping (simplified, for demonstration)
    IP_RANGES = {
        # Major cloud providers
        '3.0.0.0/8': {'provider': 'Amazon', 'region': 'US'},
        '52.0.0.0/8': {'provider': 'Amazon', 'region': 'US'},
        '54.0.0.0/8': {'provider': 'Amazon', 'region': 'US'},
        '13.0.0.0/8': {'provider': 'Microsoft', 'region': 'US'},
        '20.0.0.0/8': {'provider': 'Microsoft', 'region': 'US'},
        '104.0.0.0/8': {'provider': 'Microsoft', 'region': 'US'},
        '35.0.0.0/8': {'provider': 'Google', 'region': 'US'},
        '216.0.0.0/8': {'provider': 'Various', 'region': 'US'},
        # APNIC ranges
        '1.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '14.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '27.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '36.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '39.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '42.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '49.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '58.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '59.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '61.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '101.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '106.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '110.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '111.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '112.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '113.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '114.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '115.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '116.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '117.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '118.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '119.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '120.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '121.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '122.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '123.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '124.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        '125.0.0.0/8': {'provider': 'APNIC', 'region': 'AP'},
        # RIPE (Europe)
        '2.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '5.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '31.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '37.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '46.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '62.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '77.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '78.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '79.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '80.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '81.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '82.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '83.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '84.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '85.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '86.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '87.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '88.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '89.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '91.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '93.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '94.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '95.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        '109.0.0.0/8': {'provider': 'RIPE', 'region': 'EU'},
        # LACNIC (Latin America)
        '177.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '179.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '181.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '186.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '187.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '189.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '190.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '191.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        '200.0.0.0/8': {'provider': 'LACNIC', 'region': 'SA'},
        # AfriNIC (Africa)
        '41.0.0.0/8': {'provider': 'AfriNIC', 'region': 'AF'},
        '102.0.0.0/8': {'provider': 'AfriNIC', 'region': 'AF'},
        '197.0.0.0/8': {'provider': 'AfriNIC', 'region': 'AF'},
    }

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
        """Collect geolocation data for the target."""
        ip = self._resolve_ip(target)

        if not ip:
            return {
                'error': 'Could not resolve IP address',
                'ip': None,
            }

        result = {
            'ip': ip,
            'version': 4,
            'is_private': False,
            'is_loopback': False,
            'network': None,
            'region': None,
            'provider': None,
            'reverse_dns': None,
            'source': 'builtin',
        }

        try:
            ip_obj = ipaddress.ip_address(ip)
            result['is_private'] = ip_obj.is_private
            result['is_loopback'] = ip_obj.is_loopback
            result['network'] = str(ipaddress.ip_network(f"{ip}/24", strict=False))
        except ValueError:
            pass

        # Reverse DNS
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            result['reverse_dns'] = hostname
        except (socket.herror, socket.gaierror, OSError):
            pass

        # Built-in IP range lookup
        for cidr, info in self.IP_RANGES.items():
            try:
                network = ipaddress.ip_network(cidr, strict=False)
                if ip_obj in network:
                    result['region'] = info['region']
                    result['provider'] = info['provider']
                    break
            except (ValueError, TypeError):
                continue

        if not result['region']:
            result['region'] = 'Unknown'
            result['provider'] = 'Unknown'

        return result

    def _resolve_ip(self, target):
        """Resolve target to IP address."""
        if target['type'] == 'ip':
            return target['value']

        hostname = None
        if target['type'] == 'domain':
            hostname = target['value']
        elif target['type'] == 'url':
            hostname = target['metadata'].get('hostname')

        if hostname:
            try:
                return socket.gethostbyname(hostname)
            except socket.gaierror:
                pass

        return None
