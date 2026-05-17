#!/usr/bin/env python3
"""
IntelHub HTTP Headers Collector - Web server HTTP header analysis

Analyzes HTTP response headers to extract:
- Server technology information
- Security headers assessment
- Caching configuration
- Content type and encoding
"""

import socket
import ssl
import re
from urllib.parse import urlparse


class HTTPHeadersCollector:
    """HTTP response header analysis collector."""

    name = 'http_headers'
    description = 'Analyze HTTP response headers for security and technology info'
    target_types = ['domain', 'url', 'ip']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['http', 'headers', 'security', 'web']

    SECURITY_HEADERS = {
        'strict-transport-security': {
            'name': 'HSTS',
            'description': 'HTTP Strict Transport Security',
            'importance': 'high',
        },
        'content-security-policy': {
            'name': 'CSP',
            'description': 'Content Security Policy',
            'importance': 'high',
        },
        'x-content-type-options': {
            'name': 'X-Content-Type-Options',
            'description': 'Prevents MIME type sniffing',
            'importance': 'medium',
        },
        'x-frame-options': {
            'name': 'X-Frame-Options',
            'description': 'Clickjacking protection',
            'importance': 'medium',
        },
        'x-xss-protection': {
            'name': 'X-XSS-Protection',
            'description': 'Cross-site scripting filter',
            'importance': 'low',
        },
        'referrer-policy': {
            'name': 'Referrer-Policy',
            'description': 'Controls referrer information',
            'importance': 'medium',
        },
        'permissions-policy': {
            'name': 'Permissions-Policy',
            'description': 'Controls browser features',
            'importance': 'medium',
        },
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
        """Collect and analyze HTTP headers."""
        hostname, port, use_ssl = self._parse_target(target)
        timeout = config.get('http_timeout', 15) if config else 15

        result = {
            'url': f"{'https' if use_ssl else 'http'}://{hostname}:{port}",
            'hostname': hostname,
            'status_code': None,
            'headers': {},
            'server': None,
            'technology': [],
            'security_analysis': {
                'present': [],
                'missing': [],
                'score': 0,
                'max_score': 0,
            },
            'cookies': [],
            'redirects': [],
        }

        try:
            raw_headers = self._fetch_headers(hostname, port, use_ssl, timeout)
            if raw_headers:
                parsed = self._parse_headers(raw_headers)
                result['headers'] = parsed

                # Extract server info
                if 'server' in parsed:
                    result['server'] = parsed['server']
                    result['technology'].append(parsed['server'])

                # Detect technology from headers
                tech = self._detect_technology(parsed)
                result['technology'].extend(tech)

                # Security header analysis
                security = self._analyze_security(parsed)
                result['security_analysis'] = security

                # Extract cookies
                if 'set-cookie' in parsed:
                    cookies = parsed['set-cookie']
                    if isinstance(cookies, str):
                        cookies = [cookies]
                    result['cookies'] = [
                        c.split(';')[0].strip() for c in cookies
                    ]

        except Exception as e:
            result['error'] = str(e)

        return result

    def _parse_target(self, target):
        """Parse target into hostname, port, and SSL flag."""
        if target['type'] == 'url':
            meta = target['metadata']
            return meta['hostname'], meta['port'], meta['is_https']
        elif target['type'] == 'domain':
            return target['value'], 443, True
        elif target['type'] == 'ip':
            return target['value'], 80, False
        return target['display'], 80, False

    def _fetch_headers(self, hostname, port, use_ssl, timeout):
        """Fetch raw HTTP headers."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)

        try:
            if use_ssl:
                context = ssl.create_default_context()
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                sock = context.wrap_socket(sock, server_hostname=hostname)

            sock.connect((hostname, port))

            request = (
                f"HEAD / HTTP/1.1\r\n"
                f"Host: {hostname}\r\n"
                f"User-Agent: IntelHub/1.0\r\n"
                f"Accept: */*\r\n"
                f"Connection: close\r\n"
                f"\r\n"
            )
            sock.sendall(request.encode())

            response = b''
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
                if b'\r\n\r\n' in response:
                    break

            return response.decode('utf-8', errors='replace')
        finally:
            sock.close()

    def _parse_headers(self, raw):
        """Parse raw HTTP response into headers dict."""
        headers = {}
        lines = raw.split('\r\n')

        # First line is status
        if lines:
            status_match = re.match(r'HTTP/[\d.]+\s+(\d+)', lines[0])
            if status_match:
                headers['_status_code'] = int(status_match.group(1))

        for line in lines[1:]:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()

                if key in headers:
                    if isinstance(headers[key], list):
                        headers[key].append(value)
                    else:
                        headers[key] = [headers[key], value]
                else:
                    headers[key] = value

        return headers

    def _detect_technology(self, headers):
        """Detect technology from HTTP headers."""
        tech = []
        indicators = {
            'x-powered-by': 'Powered By',
            'x-aspnet-version': 'ASP.NET',
            'x-drupal-cache': 'Drupal',
            'x-generator': 'Generator',
            'x-pingback': 'WordPress',
            'link': 'Link Header',
        }

        for header, label in indicators.items():
            if header in headers:
                value = headers[header]
                if isinstance(value, list):
                    value = value[0]
                tech.append(f"{label}: {value}")

        return tech

    def _analyze_security(self, headers):
        """Analyze security headers presence."""
        present = []
        missing = []
        score = 0
        max_score = 0

        for header, info in self.SECURITY_HEADERS.items():
            max_score += 1
            if header in headers:
                present.append({
                    'name': info['name'],
                    'header': header,
                    'value': headers[header],
                    'importance': info['importance'],
                })
                score += 1
            else:
                missing.append({
                    'name': info['name'],
                    'header': header,
                    'description': info['description'],
                    'importance': info['importance'],
                })

        return {
            'present': present,
            'missing': missing,
            'score': score,
            'max_score': max_score,
            'percentage': round((score / max_score * 100) if max_score > 0 else 0, 1),
        }
