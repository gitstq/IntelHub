#!/usr/bin/env python3
"""
IntelHub Configuration Manager - Persistent configuration with defaults

Manages user preferences, collector settings, and runtime configuration.
Configuration is stored in JSON format in the user's home directory.
"""

import json
import os
import copy

# Default configuration
DEFAULT_CONFIG = {
    # General settings
    'version': '1.0.0',
    'default_timeout': 30,
    'max_workers': 5,
    'deep_scan': False,
    'output_format': 'table',
    'theme': 'auto',
    'language': 'en',

    # Directory settings
    'history_dir': '~/.intelhub/history',
    'report_dir': '~/.intelhub/reports',
    'cache_dir': '~/.intelhub/cache',
    'log_dir': '~/.intelhub/logs',

    # Collector settings
    'enabled_collectors': [
        'dns_resolver',
        'whois_lookup',
        'ip_geolocation',
        'http_headers',
        'ssl_certificate',
        'tech_detect',
        'port_scanner',
        'subdomain_enum',
        'email_harvest',
        'social_links',
    ],

    # DNS settings
    'dns_servers': [
        '8.8.8.8',
        '1.1.1.1',
        '9.9.9.9',
    ],
    'dns_timeout': 5,
    'dns_record_types': ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA'],

    # HTTP settings
    'http_timeout': 15,
    'http_user_agent': 'IntelHub/1.0 (OSINT Research Tool)',
    'http_follow_redirects': True,
    'http_max_redirects': 10,

    # Port scanner settings
    'port_scan_top_ports': 100,
    'port_scan_timeout': 3,
    'port_scan_common_ports': [
        21, 22, 23, 25, 53, 80, 110, 143, 443, 445,
        993, 995, 1433, 1521, 3306, 3389, 5432, 5900,
        6379, 8080, 8443, 8888, 9090, 27017,
    ],

    # SSL/TLS settings
    'ssl_check_expired': True,
    'ssl_check_self_signed': True,
    'ssl_warning_days': 30,

    # Subdomain enumeration
    'subdomain_wordlist': [
        'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop',
        'ns1', 'ns2', 'dns', 'dns1', 'dns2', 'mx', 'mx1', 'mx2',
        'api', 'dev', 'staging', 'test', 'admin', 'portal', 'blog',
        'cdn', 'static', 'media', 'img', 'images', 'assets', 'css',
        'js', 'app', 'm', 'mobile', 'vpn', 'remote', 'git', 'svn',
        'ci', 'jenkins', 'jira', 'wiki', 'docs', 'doc', 'help',
        'support', 'forum', 'shop', 'store', 'pay', 'billing',
        'auth', 'login', 'sso', 'oauth', 'openid', 's3', 'bucket',
        'db', 'database', 'redis', 'elastic', 'kibana', 'grafana',
        'prometheus', 'monitor', 'status', 'health', 'metrics',
        'backup', 'old', 'new', 'beta', 'alpha', 'demo', 'sandbox',
    ],

    # Report settings
    'report_include_raw': False,
    'report_max_findings': 100,

    # Privacy settings
    'anonymize_results': False,
    'exclude_private_ips': True,
}


class ConfigManager:
    """
    Manages IntelHub configuration with persistent storage.

    Configuration is loaded from ~/.intelhub/config.json,
    with sensible defaults for any missing values.
    """

    def __init__(self, config_path=None):
        """
        Initialize configuration manager.

        Args:
            config_path: Custom config file path (default: ~/.intelhub/config.json)
        """
        self.config_dir = os.path.expanduser('~/.intelhub')
        self.config_path = config_path or os.path.join(
            self.config_dir, 'config.json'
        )
        self._config = {}
        self._load()

    def _load(self):
        """Load configuration from file, merging with defaults."""
        self._config = copy.deepcopy(DEFAULT_CONFIG)

        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                self._deep_merge(self._config, user_config)
            except (json.JSONDecodeError, IOError) as e:
                print(f"  [WARN] Config load error: {e}. Using defaults.")

        # Expand paths
        for key in ['history_dir', 'report_dir', 'cache_dir', 'log_dir']:
            if key in self._config:
                self._config[key] = os.path.expanduser(self._config[key])

    def _deep_merge(self, base, override):
        """Deep merge override dict into base dict."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def save(self):
        """Save current configuration to file."""
        os.makedirs(self.config_dir, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    def get(self, key, default=None):
        """Get a configuration value."""
        return self._config.get(key, default)

    def set(self, key, value):
        """Set a configuration value and save."""
        self._config[key] = value
        self.save()

    def get_all(self):
        """Get all configuration values."""
        return dict(self._config)

    def reset(self):
        """Reset configuration to defaults."""
        self._config = copy.deepcopy(DEFAULT_CONFIG)
        self.save()

    def get_enabled_collectors(self):
        """Get list of enabled collector names."""
        return list(self._config.get('enabled_collectors', []))

    def enable_collector(self, name):
        """Enable a collector module."""
        enabled = self._config.get('enabled_collectors', [])
        if name not in enabled:
            enabled.append(name)
            self._config['enabled_collectors'] = enabled
            self.save()

    def disable_collector(self, name):
        """Disable a collector module."""
        enabled = self._config.get('enabled_collectors', [])
        if name in enabled:
            enabled.remove(name)
            self._config['enabled_collectors'] = enabled
            self.save()

    def is_collector_enabled(self, name):
        """Check if a collector is enabled."""
        return name in self._config.get('enabled_collectors', [])
