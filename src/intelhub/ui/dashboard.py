#!/usr/bin/env python3
"""
IntelHub TUI Dashboard - Interactive terminal dashboard
"""


class Dashboard:
    """Interactive terminal-based dashboard for IntelHub."""

    def __init__(self, theme='auto'):
        """Initialize the dashboard."""
        self.theme = theme
        self._running = False

    def run(self, auto_refresh=0):
        """
        Run the dashboard.

        Args:
            auto_refresh: Auto-refresh interval in seconds (0=manual)
        """
        self._running = True
        self._draw_welcome()

        while self._running:
            self._draw_menu()
            choice = input("\n  > ").strip().lower()

            if choice == 'q' or choice == 'quit' or choice == 'exit':
                self._running = False
            elif choice == '1':
                self._show_recent_scans()
            elif choice == '2':
                self._show_collector_status()
            elif choice == '3':
                self._show_statistics()
            elif choice == '4':
                self._show_config()
            elif choice == '5':
                print("\n  Quick Scan Mode")
                target = input("  Enter target: ").strip()
                if target:
                    self._quick_scan(target)
            elif choice == 'h' or choice == 'help':
                self._show_help()
            else:
                print(f"\n  Unknown command: {choice}. Type 'h' for help.")

    def cleanup(self):
        """Clean up dashboard resources."""
        self._running = False

    def _draw_welcome(self):
        """Draw welcome screen."""
        print("""
  ╔══════════════════════════════════════════════════╗
  ║           IntelHub TUI Dashboard v1.0.0          ║
  ║    Multi-Source OSINT Intelligence Engine         ║
  ╚══════════════════════════════════════════════════╝
""")

    def _draw_menu(self):
        """Draw main menu."""
        print("""
  ┌─ Main Menu ──────────────────────────────────┐
  │                                               │
  │   [1] Recent Scans                            │
  │   [2] Collector Status                        │
  │   [3] Statistics                              │
  │   [4] Configuration                           │
  │   [5] Quick Scan                              │
  │   [h] Help                                    │
  │   [q] Quit                                    │
  │                                               │
  └───────────────────────────────────────────────┘
""")

    def _show_recent_scans(self):
        """Show recent scan results."""
        print("\n  Recent Scans:")
        print("  (No scans in current session. Use 'intelhub scan' to start)")
        print()

    def _show_collector_status(self):
        """Show collector module status."""
        from intelhub.core.registry import CollectorRegistry
        from intelhub.core.config import ConfigManager

        registry = CollectorRegistry()
        config = ConfigManager()
        enabled = config.get_enabled_collectors()

        print("\n  Collector Modules:")
        print(f"  {'Name':<20} {'Status':<8} {'Description'}")
        print(f"  {'─'*20} {'─'*8} {'─'*40}")

        for name, collector in sorted(registry.get_all().items()):
            info = collector.get_info()
            status = 'ON' if name in enabled else 'OFF'
            desc = info['description'][:38]
            print(f"  {name:<20} {status:<8} {desc}")

        print(f"\n  Total: {len(enabled)} enabled / {registry.count} available")
        print()

    def _show_statistics(self):
        """Show scan statistics."""
        print("\n  Statistics:")
        print("  (No statistics available in current session)")
        print()

    def _show_config(self):
        """Show current configuration."""
        from intelhub.core.config import ConfigManager

        config = ConfigManager()
        settings = config.get_all()

        print("\n  Current Configuration:")
        for key, value in sorted(settings.items()):
            if isinstance(value, (list, dict)):
                import json
                value_str = json.dumps(value, ensure_ascii=False)
            else:
                value_str = str(value)
            if len(value_str) > 60:
                value_str = value_str[:57] + '...'
            print(f"    {key:<30} = {value_str}")
        print()

    def _quick_scan(self, target):
        """Perform a quick scan from dashboard."""
        from intelhub.core.engine import ScanEngine
        from intelhub.core.target import TargetParser
        from intelhub.core.config import ConfigManager

        print(f"\n  Scanning {target}...\n")

        try:
            parser = TargetParser()
            target_info = parser.parse(target)
        except ValueError as e:
            print(f"  Error: {e}")
            return

        config = ConfigManager()
        engine = ScanEngine(config=config, timeout=10)
        collectors = config.get_enabled_collectors()[:5]  # Quick: first 5

        for name in collectors:
            try:
                result = engine.run_collector(name, target_info, timeout=5)
                print(f"  ✓ {name}: {len(result) if isinstance(result, (dict, list)) else 'OK'}")
            except Exception as e:
                print(f"  ✗ {name}: {e}")

        print()

    def _show_help(self):
        """Show help information."""
        print("""
  Help:
    1     - View recent scan results
    2     - Check collector module status
    3     - View scan statistics
    4     - View/edit configuration
    5     - Start a quick scan
    h     - Show this help
    q     - Quit dashboard

  Tips:
    - Use 'intelhub scan <target>' for full scans
    - Use 'intelhub report <target>' for detailed reports
    - Use 'intelhub modules' to manage collectors
""")
