#!/usr/bin/env python3
"""
IntelHub Test Suite - Core functionality tests
"""

import sys
import os
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestTargetParser(unittest.TestCase):
    """Test target parsing functionality."""

    def setUp(self):
        from intelhub.core.target import TargetParser
        self.parser = TargetParser()

    def test_parse_domain(self):
        """Test domain parsing."""
        result = self.parser.parse('example.com')
        self.assertEqual(result['type'], 'domain')
        self.assertEqual(result['value'], 'example.com')
        self.assertEqual(result['metadata']['tld'], 'com')

    def test_parse_subdomain(self):
        """Test subdomain parsing."""
        result = self.parser.parse('www.example.com')
        self.assertEqual(result['type'], 'domain')
        self.assertEqual(result['metadata']['subdomain'], 'www')
        self.assertTrue(result['metadata']['is_subdomain'])

    def test_parse_ipv4(self):
        """Test IPv4 parsing."""
        result = self.parser.parse('8.8.8.8')
        self.assertEqual(result['type'], 'ip')
        self.assertEqual(result['value'], '8.8.8.8')
        self.assertFalse(result['metadata']['is_private'])

    def test_parse_ipv4_private(self):
        """Test private IPv4 parsing."""
        result = self.parser.parse('192.168.1.1')
        self.assertEqual(result['type'], 'ip')
        self.assertTrue(result['metadata']['is_private'])

    def test_parse_url(self):
        """Test URL parsing."""
        result = self.parser.parse('https://example.com/path')
        self.assertEqual(result['type'], 'url')
        self.assertEqual(result['metadata']['scheme'], 'https')
        self.assertEqual(result['metadata']['hostname'], 'example.com')

    def test_parse_url_without_scheme(self):
        """Test URL without scheme."""
        result = self.parser.parse('example.com')
        self.assertEqual(result['type'], 'domain')

    def test_parse_email(self):
        """Test email parsing."""
        result = self.parser.parse('admin@example.com')
        self.assertEqual(result['type'], 'email')
        self.assertEqual(result['metadata']['local_part'], 'admin')

    def test_parse_invalid(self):
        """Test invalid target."""
        with self.assertRaises(ValueError):
            self.parser.parse('')

    def test_parse_with_type_override(self):
        """Test type override."""
        result = self.parser.parse('example.com', 'domain')
        self.assertEqual(result['type'], 'domain')


class TestConfigManager(unittest.TestCase):
    """Test configuration management."""

    def setUp(self):
        from intelhub.core.config import ConfigManager
        import tempfile
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, 'config.json')
        self.config = ConfigManager(config_path=self.config_path)

    def test_get_default(self):
        """Test getting default values."""
        self.assertEqual(self.config.get('default_timeout'), 30)

    def test_set_and_get(self):
        """Test setting and getting values."""
        self.config.set('test_key', 'test_value')
        self.assertEqual(self.config.get('test_key'), 'test_value')

    def test_get_all(self):
        """Test getting all configuration."""
        all_config = self.config.get_all()
        self.assertIsInstance(all_config, dict)
        self.assertIn('default_timeout', all_config)

    def test_enable_collector(self):
        """Test enabling a collector."""
        self.config.enable_collector('test_collector')
        self.assertTrue(self.config.is_collector_enabled('test_collector'))

    def test_disable_collector(self):
        """Test disabling a collector."""
        self.config.enable_collector('test_collector')
        self.config.disable_collector('test_collector')
        self.assertFalse(self.config.is_collector_enabled('test_collector'))

    def test_get_enabled_collectors(self):
        """Test getting enabled collectors list."""
        enabled = self.config.get_enabled_collectors()
        self.assertIsInstance(enabled, list)
        self.assertIn('dns_resolver', enabled)

    def test_reset(self):
        """Test configuration reset."""
        self.config.set('test_key', 'test_value')
        self.config.reset()
        self.assertIsNone(self.config.get('test_key'))


class TestCollectorRegistry(unittest.TestCase):
    """Test collector registry."""

    def setUp(self):
        from intelhub.core.registry import CollectorRegistry
        self.registry = CollectorRegistry()

    def test_builtin_collectors(self):
        """Test that built-in collectors are registered."""
        names = self.registry.get_all_names()
        self.assertIn('dns_resolver', names)
        self.assertIn('http_headers', names)
        self.assertIn('ssl_certificate', names)

    def test_get_collector(self):
        """Test getting a collector."""
        collector = self.registry.get('dns_resolver')
        self.assertIsNotNone(collector)

    def test_get_unknown_collector(self):
        """Test getting unknown collector."""
        collector = self.registry.get('nonexistent')
        self.assertIsNone(collector)

    def test_collector_count(self):
        """Test collector count."""
        self.assertGreaterEqual(self.registry.count, 10)

    def test_get_by_target_type(self):
        """Test filtering by target type."""
        domain_collectors = self.registry.get_by_target_type('domain')
        self.assertGreater(len(domain_collectors), 0)


class TestOutputFormatter(unittest.TestCase):
    """Test output formatting."""

    def test_format_json(self):
        """Test JSON output format."""
        from intelhub.ui.output import OutputFormatter
        formatter = OutputFormatter()
        # Just verify it doesn't crash
        results = {'test': {'status': 'success', 'data': {'key': 'value'}}}
        target = {'display': 'test.com', 'type': 'domain'}
        formatter.format_results(results, target, 'json')

    def test_format_table(self):
        """Test table output format."""
        from intelhub.ui.output import OutputFormatter
        formatter = OutputFormatter()
        results = {'test': {'status': 'success', 'data': {}}}
        target = {'display': 'test.com', 'type': 'domain'}
        formatter.format_results(results, target, 'table')


class TestScanEngine(unittest.TestCase):
    """Test scan engine."""

    def test_engine_init(self):
        """Test engine initialization."""
        from intelhub.core.engine import ScanEngine
        engine = ScanEngine()
        self.assertIsNotNone(engine)

    def test_get_summary_empty(self):
        """Test summary with no results."""
        from intelhub.core.engine import ScanEngine
        engine = ScanEngine()
        summary = engine.get_summary()
        self.assertEqual(summary['total'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
