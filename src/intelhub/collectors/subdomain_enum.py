#!/usr/bin/env python3
"""
IntelHub Subdomain Enumeration Collector - Discover subdomains

Enumerates subdomains using:
- DNS resolution of common subdomain prefixes
- Certificate Transparency logs (via system tools)
- Dictionary-based enumeration
"""

import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


class SubdomainEnumCollector:
    """Subdomain enumeration collector."""

    name = 'subdomain_enum'
    description = 'Discover subdomains using DNS enumeration'
    target_types = ['domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['subdomain', 'enumeration', 'dns', 'discovery']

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
        """Enumerate subdomains for the target."""
        domain = self._extract_domain(target)
        if not domain:
            return {'error': 'Cannot extract domain from target'}

        # Get wordlist
        if config:
            wordlist = config.get('subdomain_wordlist', [])
        else:
            wordlist = self._default_wordlist()

        if deep:
            wordlist.extend(self._extended_wordlist())

        result = {
            'domain': domain,
            'subdomains': [],
            'total_tested': len(wordlist),
            'total_found': 0,
            'scan_time': None,
            'method': 'dns_resolution',
        }

        start_time = time.time()

        # Resolve subdomains concurrently
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {
                executor.submit(
                    self._resolve_subdomain, f"{prefix}.{domain}"
                ): prefix
                for prefix in wordlist
            }

            for future in as_completed(futures):
                prefix = futures[future]
                try:
                    ip = future.result()
                    if ip:
                        subdomain = f"{prefix}.{domain}"
                        result['subdomains'].append({
                            'subdomain': subdomain,
                            'ip': ip,
                            'prefix': prefix,
                        })
                except Exception:
                    pass

        result['total_found'] = len(result['subdomains'])
        result['subdomains'].sort(key=lambda x: x['subdomain'])
        result['scan_time'] = round(time.time() - start_time, 2)

        return result

    def _extract_domain(self, target):
        """Extract root domain from target."""
        if target['type'] == 'url':
            return target['metadata'].get('hostname', '')
        elif target['type'] == 'domain':
            meta = target.get('metadata', {})
            return meta.get('root_domain', target['value'])
        return None

    def _resolve_subdomain(self, fqdn, timeout=2):
        """Try to resolve a subdomain."""
        try:
            return socket.gethostbyname(fqdn)
        except socket.gaierror:
            return None

    def _default_wordlist(self):
        """Return default subdomain wordlist."""
        return [
            'www', 'mail', 'ftp', 'smtp', 'pop', 'imap', 'ns1', 'ns2',
            'dns', 'dns1', 'dns2', 'mx', 'mx1', 'mx2', 'api', 'dev',
            'staging', 'test', 'admin', 'portal', 'blog', 'cdn', 'static',
            'media', 'img', 'images', 'assets', 'app', 'm', 'mobile',
            'vpn', 'remote', 'git', 'svn', 'ci', 'jenkins', 'jira',
            'wiki', 'docs', 'doc', 'help', 'support', 'forum', 'shop',
            'store', 'pay', 'billing', 'auth', 'login', 'sso', 's3',
            'db', 'database', 'redis', 'elastic', 'kibana', 'grafana',
            'monitor', 'status', 'health', 'metrics', 'backup', 'old',
            'new', 'beta', 'alpha', 'demo', 'sandbox', 'internal',
            'intranet', ' extranet', 'web', 'webmail', 'email', 'news',
            'video', 'tv', 'radio', 'music', 'game', 'games', 'play',
            'search', 'find', 'map', 'maps', 'geo', 'location',
            'analytics', 'data', 'bigdata', 'ml', 'ai', 'mlflow',
            'tensorboard', 'jupyter', 'notebook', 'colab',
        ]

    def _extended_wordlist(self):
        """Return extended subdomain wordlist for deep scan."""
        return [
            'dev1', 'dev2', 'staging1', 'staging2', 'test1', 'test2',
            'prod', 'production', 'preprod', 'pre-prod', 'uat',
            'qa', 'qc', 'stage', 'release', 'canary', 'green', 'blue',
            'us', 'eu', 'ap', 'cn', 'jp', 'uk', 'de', 'fr', 'sg',
            'east', 'west', 'north', 'south', 'central',
            'web1', 'web2', 'app1', 'app2', 'api1', 'api2',
            'lb', 'nginx', 'proxy', 'edge', 'cdn1', 'cdn2',
            'log', 'logs', 'logging', 'audit', 'trace', 'jaeger',
            'vault', 'secret', 'key', 'keys', 'cert', 'pki',
            'registry', 'docker', 'k8s', 'kubernetes', 'helm',
            'consul', 'etcd', 'zookeeper', 'kafka', 'rabbitmq',
            'minio', 's3', 'storage', 'nfs', 'ceph',
            'ldap', 'ad', 'active-directory', 'oauth', 'saml',
            'smtp2', 'pop3', 'imap2', 'webdisk', 'cpanel', 'whm',
            'autodiscover', 'lyncdiscover', 'sip', 'meet',
            'remote2', 'rdp', 'vnc', 'ssh', 'telnet', 'ftp2',
        ]
