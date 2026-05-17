#!/usr/bin/env python3
"""
IntelHub SSL Certificate Collector - TLS/SSL certificate analysis

Analyzes SSL/TLS certificates to extract:
- Certificate validity dates
- Issuer information
- Subject Alternative Names
- Protocol and cipher information
- Certificate chain details
"""

import socket
import ssl
import datetime


class SSLCertificateCollector:
    """SSL/TLS certificate analysis collector."""

    name = 'ssl_certificate'
    description = 'Analyze SSL/TLS certificates for validity and security'
    target_types = ['domain', 'url', 'ip']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['ssl', 'tls', 'certificate', 'security']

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
        """Collect SSL certificate information."""
        hostname, port = self._parse_target(target)
        timeout = config.get('http_timeout', 15) if config else 15
        warning_days = config.get('ssl_warning_days', 30) if config else 30

        result = {
            'hostname': hostname,
            'port': port,
            'protocol_version': None,
            'cipher': None,
            'subject': {},
            'issuer': {},
            'validity': {},
            'san': [],
            'serial_number': None,
            'fingerprint_sha256': None,
            'issues': [],
            'score': None,
        }

        try:
            # Create SSL context
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            with socket.create_connection((hostname, port), timeout=timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    # Protocol info
                    result['protocol_version'] = ssock.version() or 'Unknown'
                    cipher = ssock.cipher()
                    if cipher:
                        result['cipher'] = {
                            'name': cipher[0],
                            'protocol': cipher[1],
                            'bits': cipher[2],
                        }

                    # Get certificate
                    cert = ssock.getpeercert(binary_form=True)
                    cert_dict = ssock.getpeercert()

                    if cert:
                        # Fingerprint
                        import hashlib
                        result['fingerprint_sha256'] = hashlib.sha256(cert).hexdigest()

                    if cert_dict:
                        # Subject
                        result['subject'] = self._parse_name(cert_dict.get('subject', {}))
                        # Issuer
                        result['issuer'] = self._parse_name(cert_dict.get('issuer', {}))
                        # Serial
                        result['serial_number'] = cert_dict.get('serialNumber', '')
                        # Validity
                        not_before = cert_dict.get('notBefore', '')
                        not_after = cert_dict.get('notAfter', '')

                        result['validity'] = {
                            'not_before': not_before,
                            'not_after': not_after,
                            'days_remaining': None,
                            'is_expired': False,
                            'is_valid': True,
                        }

                        if not_after:
                            try:
                                expiry = datetime.datetime.strptime(
                                    not_after, '%b %d %H:%M:%S %Y %Z'
                                )
                                now = datetime.datetime.utcnow()
                                days_left = (expiry - now).days
                                result['validity']['days_remaining'] = days_left
                                result['validity']['is_expired'] = days_left < 0
                                result['validity']['is_valid'] = days_left > 0

                                if days_left < 0:
                                    result['issues'].append(
                                        f"Certificate EXPIRED {abs(days_left)} days ago"
                                    )
                                elif days_left <= warning_days:
                                    result['issues'].append(
                                        f"Certificate expires in {days_left} days"
                                    )
                            except ValueError:
                                pass

                        # SAN
                        san = cert_dict.get('subjectAltName', [])
                        result['san'] = [
                            {'type': entry[0], 'value': entry[1]}
                            for entry in san
                        ]

                    # Score
                    result['score'] = self._calculate_score(result, warning_days)

        except socket.timeout:
            result['error'] = f"Connection timeout to {hostname}:{port}"
        except socket.gaierror:
            result['error'] = f"Cannot resolve hostname: {hostname}"
        except ssl.SSLError as e:
            result['error'] = f"SSL error: {e}"
            result['issues'].append(f"SSL/TLS error: {e}")
        except ConnectionRefusedError:
            result['error'] = f"Connection refused: {hostname}:{port}"
        except Exception as e:
            result['error'] = str(e)

        return result

    def _parse_target(self, target):
        """Parse target into hostname and port."""
        if target['type'] == 'url':
            meta = target['metadata']
            return meta['hostname'], meta['port']
        elif target['type'] == 'domain':
            return target['value'], 443
        elif target['type'] == 'ip':
            return target['value'], 443
        return target['display'], 443

    def _parse_name(self, name_dict):
        """Parse X.509 name fields."""
        result = {}
        for field in name_dict:
            for key, value in field:
                result[key] = value
        return result

    def _calculate_score(self, result, warning_days):
        """Calculate SSL security score (0-100)."""
        score = 100
        issues = result.get('issues', [])

        for issue in issues:
            if 'EXPIRED' in issue:
                score -= 50
            elif 'expires' in issue:
                score -= 20

        if not result.get('protocol_version'):
            score -= 20
        elif 'TLSv1.0' in str(result.get('protocol_version', '')):
            score -= 30
        elif 'TLSv1.1' in str(result.get('protocol_version', '')):
            score -= 15

        if not result.get('san'):
            score -= 10

        return max(0, min(100, score))
