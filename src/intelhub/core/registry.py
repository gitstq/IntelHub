#!/usr/bin/env python3
"""
IntelHub Collector Registry - Dynamic module registration and discovery

Manages the registration and retrieval of OSINT collector modules.
Collectors are registered using a simple decorator pattern.
"""

from intelhub.collectors.base import BaseCollector
from intelhub.collectors.dns_resolver import DNSResolverCollector
from intelhub.collectors.whois_lookup import WhoisLookupCollector
from intelhub.collectors.ip_geolocation import IPGeolocationCollector
from intelhub.collectors.http_headers import HTTPHeadersCollector
from intelhub.collectors.ssl_certificate import SSLCertificateCollector
from intelhub.collectors.tech_detect import TechDetectCollector
from intelhub.collectors.port_scanner import PortScannerCollector
from intelhub.collectors.subdomain_enum import SubdomainEnumCollector
from intelhub.collectors.email_harvest import EmailHarvestCollector
from intelhub.collectors.social_links import SocialLinksCollector


class CollectorRegistry:
    """
    Registry for OSINT collector modules.

    Provides a central point for registering, discovering,
    and retrieving collector instances.
    """

    def __init__(self):
        """Initialize the registry with built-in collectors."""
        self._collectors = {}
        self._register_builtins()

    def _register_builtins(self):
        """Register all built-in collector modules."""
        builtins = [
            DNSResolverCollector,
            WhoisLookupCollector,
            IPGeolocationCollector,
            HTTPHeadersCollector,
            SSLCertificateCollector,
            TechDetectCollector,
            PortScannerCollector,
            SubdomainEnumCollector,
            EmailHarvestCollector,
            SocialLinksCollector,
        ]

        for collector_cls in builtins:
            instance = collector_cls()
            self._collectors[instance.name] = instance

    def register(self, collector):
        """
        Register a custom collector module.

        Args:
            collector: BaseCollector instance or class

        Raises:
            TypeError: If collector is not a BaseCollector subclass
        """
        if isinstance(collector, type):
            collector = collector()

        if not isinstance(collector, BaseCollector):
            raise TypeError(
                f"Collector must be a BaseCollector subclass, "
                f"got {type(collector).__name__}"
            )

        self._collectors[collector.name] = collector

    def get(self, name):
        """
        Get a collector by name.

        Args:
            name: Collector module name

        Returns:
            BaseCollector instance or None
        """
        return self._collectors.get(name)

    def get_all(self):
        """Get all registered collectors."""
        return dict(self._collectors)

    def get_all_names(self):
        """Get all registered collector names."""
        return sorted(self._collectors.keys())

    def get_by_target_type(self, target_type):
        """
        Get collectors that support a specific target type.

        Args:
            target_type: Target type string (domain, ip, url, etc.)

        Returns:
            dict: Matching collectors
        """
        return {
            name: collector
            for name, collector in self._collectors.items()
            if target_type in collector.target_types
        }

    def unregister(self, name):
        """
        Unregister a collector by name.

        Args:
            name: Collector module name

        Returns:
            bool: True if collector was found and removed
        """
        if name in self._collectors:
            del self._collectors[name]
            return True
        return False

    @property
    def count(self):
        """Number of registered collectors."""
        return len(self._collectors)
