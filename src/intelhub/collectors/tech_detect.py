#!/usr/bin/env python3
"""
IntelHub Technology Detection Collector - Web technology fingerprinting

Detects web technologies, frameworks, CMS, and services
by analyzing HTTP responses and known patterns.
"""

import socket
import ssl
import re


class TechDetectCollector:
    """Web technology detection and fingerprinting collector."""

    name = 'tech_detect'
    description = 'Detect web technologies, frameworks, and services'
    target_types = ['domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['technology', 'fingerprint', 'web', 'detection']

    # Technology signatures
    SIGNATURES = {
        'headers': {
            'x-powered-by': {
                'Express': r'Express',
                'PHP': r'PHP',
                'ASP.NET': r'ASP\.NET',
                'Next.js': r'Next\.js',
                'React': r'React',
                'Nuxt': r'Nuxt',
                'Vue': r'Vue',
                'Angular': r'Angular',
            },
            'server': {
                'nginx': r'nginx',
                'Apache': r'Apache',
                'LiteSpeed': r'LiteSpeed',
                'IIS': r'IIS|Microsoft-IIS',
                'Caddy': r'Caddy',
                'Cloudflare': r'cloudflare',
                'Varnish': r'Varnish',
                'AmazonS3': r'AmazonS3',
                'GitHub': r'GitHub',
                'Netlify': r'Netlify',
                'Vercel': r'Vercel',
            },
            'x-generator': {
                'WordPress': r'WordPress',
                'Drupal': r'Drupal',
                'Joomla': r'Joomla',
                'Ghost': r'Ghost',
                'Hexo': r'Hexo',
                'Hugo': r'Hugo',
                'Jekyll': r'Jekyll',
                'Gatsby': r'Gatsby',
                'Mediawiki': r'MediaWiki',
            },
            'x-drupal-cache': {
                'Drupal': r'.+',
            },
        },
        'meta': {
            'generator': {
                'WordPress': r'WordPress',
                'Drupal': r'Drupal',
                'Joomla': r'Joomla!',
                'Ghost': r'Ghost',
                'Hexo': r'Hexo',
                'Hugo': r'Hugo',
                'Jekyll': r'Jekyll',
                'Gatsby': r'Gatsby',
                'Shopify': r'Shopify',
                'Wix': r'Wix',
                'Squarespace': r'Squarespace',
            },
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
        """Detect web technologies for the target."""
        hostname, port, use_ssl = self._parse_target(target)
        timeout = config.get('http_timeout', 15) if config else 15

        result = {
            'hostname': hostname,
            'technologies': [],
            'categories': {
                'web_server': [],
                'cms': [],
                'framework': [],
                'cdn': [],
                'hosting': [],
                'analytics': [],
                'other': [],
            },
            'confidence': {},
        }

        try:
            # Fetch page content
            headers, body = self._fetch_page(hostname, port, use_ssl, timeout)

            # Detect from headers
            header_tech = self._detect_from_headers(headers)
            for tech, confidence in header_tech:
                result['technologies'].append(tech)
                result['confidence'][tech] = confidence

            # Detect from HTML body
            body_tech = self._detect_from_body(body)
            for tech, confidence in body_tech:
                if tech not in result['technologies']:
                    result['technologies'].append(tech)
                    result['confidence'][tech] = confidence

            # Categorize
            self._categorize(result)

        except Exception as e:
            result['error'] = str(e)

        return result

    def _parse_target(self, target):
        """Parse target into connection parameters."""
        if target['type'] == 'url':
            meta = target['metadata']
            return meta['hostname'], meta['port'], meta['is_https']
        return target['value'], 443, True

    def _fetch_page(self, hostname, port, use_ssl, timeout):
        """Fetch page headers and body."""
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
                f"GET / HTTP/1.1\r\n"
                f"Host: {hostname}\r\n"
                f"User-Agent: IntelHub/1.0\r\n"
                f"Accept: text/html\r\n"
                f"Connection: close\r\n"
                f"\r\n"
            )
            sock.sendall(request.encode())

            response = b''
            while True:
                try:
                    chunk = sock.recv(8192)
                    if not chunk:
                        break
                    response += chunk
                except socket.timeout:
                    break

            decoded = response.decode('utf-8', errors='replace')

            # Split headers and body
            if '\r\n\r\n' in decoded:
                header_part, body_part = decoded.split('\r\n\r\n', 1)
            else:
                header_part = decoded
                body_part = ''

            # Parse headers
            headers = {}
            for line in header_part.split('\r\n')[1:]:
                if ':' in line:
                    key, value = line.split(':', 1)
                    headers[key.strip().lower()] = value.strip()

            return headers, body_part

        finally:
            sock.close()

    def _detect_from_headers(self, headers):
        """Detect technologies from HTTP headers."""
        detected = []

        for header_name, techs in self.SIGNATURES['headers'].items():
            header_value = headers.get(header_name, '')
            if not header_value:
                continue

            for tech_name, pattern in techs.items():
                if re.search(pattern, header_value, re.IGNORECASE):
                    detected.append((tech_name, 'high'))

        return detected

    def _detect_from_body(self, body):
        """Detect technologies from HTML body."""
        detected = []

        if not body:
            return detected

        # Check for common CMS/framework markers
        markers = {
            'WordPress': [r'wp-content', r'wp-includes', r'wordpress'],
            'Drupal': [r'drupal\.js', r'sites/default', r'Drupal.settings'],
            'Joomla': [r'/media/jui/', r'Joomla!'],
            'React': [r'react\.js', r'__NEXT_DATA__', r'_reactRoot'],
            'Vue.js': [r'vue\.js', r'v-cloak', r'v-bind', r'__VUE'],
            'Angular': [r'ng-app', r'ng-version', r'angular'],
            'jQuery': [r'jquery', r'jQuery'],
            'Bootstrap': [r'bootstrap', r'bootstrap\.css'],
            'Tailwind': [r'tailwind', r'tw-'],
            'Next.js': [r'__NEXT_DATA__', r'_next/'],
            'Nuxt.js': [r'__NUXT__', r'_nuxt/'],
            'Svelte': [r'svelte', r'__svelte'],
            'Django': [r'csrfmiddlewaretoken', r'django'],
            'Flask': [r'flask', r'Werkzeug'],
            'Laravel': [r'laravel', r'csrf-token'],
            'Rails': [r'csrf-param', r'turbolinks', r'rails'],
            'Shopify': [r'shopify', r'Shopify\.theme'],
            'Cloudflare': [r'cloudflare', r'cf-browser-verification'],
        }

        for tech, patterns in markers.items():
            for pattern in patterns:
                if re.search(pattern, body, re.IGNORECASE):
                    detected.append((tech, 'medium'))
                    break

        return detected

    def _categorize(self, result):
        """Categorize detected technologies."""
        category_map = {
            'nginx': 'web_server', 'Apache': 'web_server', 'LiteSpeed': 'web_server',
            'IIS': 'web_server', 'Caddy': 'web_server',
            'Cloudflare': 'cdn', 'Varnish': 'cdn',
            'WordPress': 'cms', 'Drupal': 'cms', 'Joomla': 'cms',
            'Ghost': 'cms', 'Mediawiki': 'cms',
            'Express': 'framework', 'PHP': 'framework', 'ASP.NET': 'framework',
            'Django': 'framework', 'Flask': 'framework', 'Laravel': 'framework',
            'Rails': 'framework', 'Next.js': 'framework', 'Nuxt.js': 'framework',
            'React': 'framework', 'Vue.js': 'framework', 'Angular': 'framework',
            'Svelte': 'framework',
            'GitHub': 'hosting', 'Netlify': 'hosting', 'Vercel': 'hosting',
            'AmazonS3': 'hosting', 'Shopify': 'hosting',
            'jQuery': 'other', 'Bootstrap': 'other', 'Tailwind': 'other',
        }

        for tech in result['technologies']:
            cat = category_map.get(tech, 'other')
            if tech not in result['categories'][cat]:
                result['categories'][cat].append(tech)
