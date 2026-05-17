#!/usr/bin/env python3
"""
IntelHub Base Collector - Abstract base class for all collectors

All OSINT collectors must inherit from BaseCollector and implement
the collect() method.
"""

from abc import ABC, abstractmethod


class BaseCollector(ABC):
    """
    Abstract base class for OSINT data collectors.

    Provides a common interface for all collector modules,
    including metadata, validation, and result formatting.
    """

    @property
    @abstractmethod
    def name(self):
        """Unique collector identifier."""
        pass

    @property
    @abstractmethod
    def description(self):
        """Human-readable collector description."""
        pass

    @property
    @abstractmethod
    def target_types(self):
        """List of supported target types (domain, ip, url, etc.)."""
        pass

    @property
    def version(self):
        """Collector version string."""
        return "1.0.0"

    @property
    def author(self):
        """Collector author."""
        return "IntelHub Team"

    @property
    def tags(self):
        """List of tags for categorization."""
        return []

    @abstractmethod
    def collect(self, target, deep=False, config=None):
        """
        Collect OSINT data for the given target.

        Args:
            target: Parsed target information dict
            deep: Enable deep/thorough collection mode
            config: ConfigManager instance for settings

        Returns:
            dict: Collected data with standardized structure

        Raises:
            Exception: If collection fails
        """
        pass

    def get_info(self):
        """
        Get collector metadata.

        Returns:
            dict: Collector information
        """
        return {
            'name': self.name,
            'description': self.description,
            'version': self.version,
            'author': self.author,
            'target_types': self.target_types,
            'tags': self.tags,
        }

    def validate_target(self, target):
        """
        Validate that the target is compatible with this collector.

        Args:
            target: Parsed target information dict

        Returns:
            bool: True if target is compatible

        Raises:
            ValueError: If target is incompatible
        """
        target_type = target.get('type', '')
        if target_type not in self.target_types:
            raise ValueError(
                f"Collector '{self.name}' does not support "
                f"target type '{target_type}'. "
                f"Supported: {', '.join(self.target_types)}"
            )
        return True

    def format_result(self, data, status='success', message=None):
        """
        Format collection result into standard structure.

        Args:
            data: Collected data
            status: Result status (success, partial, error)
            message: Optional status message

        Returns:
            dict: Standardized result
        """
        result = {
            'collector': self.name,
            'status': status,
            'data': data,
        }
        if message:
            result['message'] = message
        return result
