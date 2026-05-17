#!/usr/bin/env python3
"""
IntelHub Social Links Collector - Discover social media profiles

Finds social media profile links and online presence
associated with a target domain.
"""

import re
import socket
import ssl


class SocialLinksCollector:
    """Social media profile discovery collector."""

    name = 'social_links'
    description = 'Discover social media profiles and online presence'
    target_types = ['domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['social', 'profiles', 'discovery', 'osint']

    SOCIAL_PATTERNS = {
        'twitter': {
            'patterns': [r'twitter\.com/([\w]+)', r'x\.com/([\w]+)'],
            'urls': ['https://twitter.com/{domain}', 'https://x.com/{domain}'],
            'name': 'Twitter/X',
        },
        'github': {
            'patterns': [r'github\.com/([\w]+)'],
            'urls': ['https://github.com/{domain}'],
            'name': 'GitHub',
        },
        'linkedin': {
            'patterns': [r'linkedin\.com/company/([\w\-]+)'],
            'urls': ['https://www.linkedin.com/company/{domain}'],
            'name': 'LinkedIn',
        },
        'facebook': {
            'patterns': [r'facebook\.com/([\w\.]+)', r'fb\.com/([\w]+)'],
            'urls': ['https://www.facebook.com/{domain}'],
            'name': 'Facebook',
        },
        'instagram': {
            'patterns': [r'instagram\.com/([\w\.]+)'],
            'urls': ['https://www.instagram.com/{domain}'],
            'name': 'Instagram',
        },
        'youtube': {
            'patterns': [r'youtube\.com/(channel|c|@)/([\w\-]+)'],
            'urls': ['https://www.youtube.com/@{domain}'],
            'name': 'YouTube',
        },
        'reddit': {
            'patterns': [r'reddit\.com/r/([\w]+)'],
            'urls': ['https://www.reddit.com/r/{domain}'],
            'name': 'Reddit',
        },
        'discord': {
            'patterns': [r'discord\.gg/([\w]+)', r'discord\.com/invite/([\w]+)'],
            'urls': [],
            'name': 'Discord',
        },
        'telegram': {
            'patterns': [r't\.me/([\w]+)'],
            'urls': ['https://t.me/{domain}'],
            'name': 'Telegram',
        },
        'mastodon': {
            'patterns': [r'mastodon\.social/@([\w]+)'],
            'urls': [],
            'name': 'Mastodon',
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
        """Discover social media links for the target."""
        domain = self._extract_domain(target)
        if not domain:
            return {'error': 'Cannot extract domain from target'}

        result = {
            'domain': domain,
            'profiles': [],
            'links_found': [],
            'total': 0,
        }

        # Scrape main page for social links
        page_links = self._scrape_social_links(domain)
        result['links_found'] = page_links

        # Check common social media URLs
        if deep:
            for platform, info in self.SOCIAL_PATTERNS.items():
                for url_template in info.get('urls', []):
                    url = url_template.format(domain=domain.replace('.', ''))
                    result['profiles'].append({
                        'platform': info['name'],
                        'url': url,
                        'source': 'guessed',
                        'verified': False,
                    })

        # Add found links
        for link in page_links:
            result['profiles'].append({
                'platform': link['platform'],
                'url': link['url'],
                'source': 'page_scrape',
                'verified': True,
            })

        result['total'] = len(result['profiles'])

        return result

    def _extract_domain(self, target):
        """Extract domain from target."""
        if target['type'] == 'url':
            return target['metadata'].get('hostname', '')
        elif target['type'] == 'domain':
            meta = target.get('metadata', {})
            return meta.get('root_domain', target['value'])
        return None

    def _scrape_social_links(self, domain):
        """Scrape the main page for social media links."""
        links = []

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)

            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            sock = context.wrap_socket(sock, server_hostname=domain)
            sock.connect((domain, 443))

            request = (
                f"GET / HTTP/1.1\r\n"
                f"Host: {domain}\r\n"
                f"User-Agent: IntelHub/1.0\r\n"
                f"Connection: close\r\n"
                f"\r\n"
            )
            sock.sendall(request.encode())

            response = b''
            while True:
                try:
                    chunk = sock.recv(16384)
                    if not chunk:
                        break
                    response += chunk
                except socket.timeout:
                    break

            sock.close()

            decoded = response.decode('utf-8', errors='replace')

            # Search for social media links
            for platform, info in self.SOCIAL_PATTERNS.items():
                for pattern in info['patterns']:
                    matches = re.findall(pattern, decoded, re.IGNORECASE)
                    for match in matches:
                        if isinstance(match, tuple):
                            match = match[-1]
                        links.append({
                            'platform': info['name'],
                            'url': f"https://{pattern.split('/')[0]}/{match}",
                            'handle': match,
                        })

        except Exception:
            pass

        # Deduplicate
        seen = set()
        unique = []
        for link in links:
            key = f"{link['platform']}:{link.get('handle', '')}"
            if key not in seen:
                seen.add(key)
                unique.append(link)

        return unique
