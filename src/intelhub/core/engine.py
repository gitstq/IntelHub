#!/usr/bin/env python3
"""
IntelHub Scan Engine - Orchestrates collector execution and result aggregation

The ScanEngine is the central coordinator that:
1. Loads and manages collector modules
2. Executes collectors with proper error handling and timeouts
3. Aggregates results from multiple collectors
4. Provides caching and deduplication
"""

import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError

from intelhub.core.registry import CollectorRegistry
from intelhub.core.config import ConfigManager


class ScanEngine:
    """
    Central scan orchestration engine.

    Coordinates the execution of multiple OSINT collectors,
    manages timeouts, and aggregates results.
    """

    def __init__(self, config=None, timeout=30, deep=False, max_workers=5):
        """
        Initialize the scan engine.

        Args:
            config: ConfigManager instance (creates default if None)
            timeout: Default per-collector timeout in seconds
            deep: Enable deep scan mode for more thorough results
            max_workers: Maximum concurrent collector threads
        """
        self.config = config or ConfigManager()
        self.timeout = timeout
        self.deep = deep
        self.max_workers = max_workers
        self.registry = CollectorRegistry()
        self._cache = {}
        self._results = {}

    def run_collector(self, name, target_info, timeout=None):
        """
        Run a single collector by name.

        Args:
            name: Collector module name
            target_info: Parsed target information dict
            timeout: Override timeout in seconds

        Returns:
            dict: Collector results

        Raises:
            ValueError: If collector not found
            RuntimeError: If collector fails
        """
        timeout = timeout or self.timeout
        collector = self.registry.get(name)

        if not collector:
            raise ValueError(f"Collector not found: {name}")

        # Check cache
        cache_key = f"{name}:{target_info['display']}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Execute with timeout
        result = {}
        exception = None

        def _execute():
            nonlocal result, exception
            try:
                result = collector.collect(
                    target=target_info,
                    deep=self.deep,
                    config=self.config
                )
            except Exception as e:
                exception = e

        thread = threading.Thread(target=_execute)
        thread.start()
        thread.join(timeout=timeout)

        if thread.is_alive():
            raise TimeoutError(f"Collector {name} timed out after {timeout}s")

        if exception:
            raise RuntimeError(f"Collector {name} failed: {exception}")

        # Cache result
        self._cache[cache_key] = result
        return result

    def run_scan(self, target_info, collectors=None, timeout=None):
        """
        Run multiple collectors concurrently.

        Args:
            target_info: Parsed target information dict
            collectors: List of collector names (None = all enabled)
            timeout: Override timeout in seconds

        Returns:
            dict: Aggregated results from all collectors
        """
        if collectors is None:
            collectors = self.config.get_enabled_collectors()

        timeout = timeout or self.timeout
        results = {}

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {}
            for name in collectors:
                future = executor.submit(
                    self.run_collector, name, target_info, timeout
                )
                futures[future] = name

            for future in as_completed(futures):
                name = futures[future]
                try:
                    result = future.result()
                    results[name] = {
                        'status': 'success',
                        'data': result
                    }
                except TimeoutError as e:
                    results[name] = {
                        'status': 'timeout',
                        'error': str(e)
                    }
                except Exception as e:
                    results[name] = {
                        'status': 'error',
                        'error': str(e)
                    }

        self._results = results
        return results

    def get_summary(self, results=None):
        """
        Generate a summary of scan results.

        Args:
            results: Scan results dict (uses cached if None)

        Returns:
            dict: Summary statistics
        """
        results = results or self._results
        if not results:
            return {'total': 0, 'success': 0, 'failed': 0, 'timeout': 0}

        summary = {
            'total': len(results),
            'success': 0,
            'failed': 0,
            'timeout': 0,
            'collectors': list(results.keys())
        }

        for r in results.values():
            status = r.get('status', 'unknown')
            if status in summary:
                summary[status] += 1

        return summary

    def clear_cache(self):
        """Clear the result cache."""
        self._cache.clear()

    def get_cached_results(self):
        """Get all cached results."""
        return dict(self._cache)
