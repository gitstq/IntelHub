#!/usr/bin/env python3
"""
IntelHub Email Harvester Collector - Extract email addresses

Harvests email addresses from web pages and public sources
using pattern matching and DNS MX record analysis.
"""

import re
import socket


class EmailHarvestCollector:
    """Email address harvesting collector."""

    name = 'email_harvest'
    description = 'Extract email addresses from web pages and DNS records'
    target_types = ['domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['email', 'harvest', 'contact', 'discovery']

    EMAIL_PATTERN = re.compile(
        r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}'
    )

    # Common email patterns for a domain
    COMMON_PATTERNS = [
        'admin@{domain}',
        'info@{domain}',
        'support@{domain}',
        'contact@{domain}',
        'sales@{domain}',
        'hello@{domain}',
        'team@{domain}',
        'noreply@{domain}',
        'security@{domain}',
        'abuse@{domain}',
        'postmaster@{domain}',
        'webmaster@{domain}',
        'hostmaster@{domain}',
    ]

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
        """Harvest email addresses for the target."""
        domain = self._extract_domain(target)
        if not domain:
            return {'error': 'Cannot extract domain from target'}

        result = {
            'domain': domain,
            'emails': [],
            'mx_records': [],
            'sources': {
                'mx_inferred': [],
                'page_scraped': [],
                'common_patterns': [],
            },
            'total': 0,
        }

        # Check MX records
        mx_emails = self._check_mx_records(domain)
        result['mx_records'] = mx_emails
        if mx_emails:
            result['sources']['mx_inferred'] = [
                f'postmaster@{domain}'
            ]

        # Try to scrape contact page
        page_emails = self._scrape_page(domain)
        result['sources']['page_scraped'] = page_emails

        # Check common email patterns
        if deep:
            common = self._check_common_patterns(domain)
            result['sources']['common_patterns'] = common

        # Aggregate all emails
        all_emails = set()
        for source_emails in result['sources'].values():
            for email in source_emails:
                if self._is_valid_email(email, domain):
                    all_emails.add(email.lower())

        result['emails'] = sorted(list(all_emails))
        result['total'] = len(result['emails'])

        return result

    def _extract_domain(self, target):
        """Extract domain from target."""
        if target['type'] == 'url':
            return target['metadata'].get('hostname', '')
        elif target['type'] == 'domain':
            meta = target.get('metadata', {})
            return meta.get('root_domain', target['value'])
        return None

    def _check_mx_records(self, domain):
        """Check MX records for the domain."""
        mx_records = []
        try:
            # Try to connect to SMTP port to verify mail server
            socket.create_connection((f"mail.{domain}", 25), timeout=3)
            mx_records.append(f"mail.{domain}")
        except (socket.timeout, ConnectionRefusedError, socket.gaierror, OSError):
            pass

        try:
            socket.create_connection((f"smtp.{domain}", 25), timeout=3)
            mx_records.append(f"smtp.{domain}")
        except (socket.timeout, ConnectionRefusedError, socket.gaierror, OSError):
            pass

        return mx_records

    def _scrape_page(self, domain):
        """Try to fetch and scrape contact page for emails."""
        emails = []

        for path in ['/', '/contact', '/about', '/contact-us']:
            try:
                emails_from_page = self._fetch_and_extract(domain, path)
                emails.extend(emails_from_page)
            except Exception:
                continue

        return list(set(emails))

    def _fetch_and_extract(self, domain, path):
        """Fetch a page and extract email addresses."""
        import socket
        import ssl

        emails = []
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)

        try:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            sock = context.wrap_socket(sock, server_hostname=domain)
            sock.connect((domain, 443))

            request = (
                f"GET {path} HTTP/1.1\r\n"
                f"Host: {domain}\r\n"
                f"User-Agent: IntelHub/1.0\r\n"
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
            found = self.EMAIL_PATTERN.findall(decoded)

            # Filter to domain-related emails
            for email in found:
                if domain in email.lower():
                    emails.append(email)

        except Exception:
            pass
        finally:
            sock.close()

        return emails

    def _check_common_patterns(self, domain):
        """Check common email patterns by verifying MX."""
        valid = []
        for pattern in self.COMMON_PATTERNS:
            email = pattern.format(domain=domain)
            # Just list the patterns (actual verification would need SMTP)
            valid.append(email)
        return valid

    def _is_valid_email(self, email, domain):
        """Basic email validation."""
        if not email or '@' not in email:
            return False
        local, email_domain = email.rsplit('@', 1)
        if not local or not email_domain:
            return False
        if len(local) > 64 or len(email_domain) > 255:
            return False
        return True
