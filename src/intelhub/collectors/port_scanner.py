#!/usr/bin/env python3
"""
IntelHub Port Scanner Collector - TCP port scanning

Performs TCP connect-based port scanning to identify
open ports and running services.
"""

import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


class PortScannerCollector:
    """TCP port scanning collector."""

    name = 'port_scanner'
    description = 'Scan common TCP ports for open services'
    target_types = ['ip', 'domain', 'url']
    version = '1.0.0'
    author = 'IntelHub Team'
    tags = ['port', 'scan', 'network', 'service']

    # Common service ports with descriptions
    SERVICE_PORTS = {
        21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
        80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS', 445: 'SMB',
        993: 'IMAPS', 995: 'POP3S', 1433: 'MSSQL', 1521: 'Oracle',
        3306: 'MySQL', 3389: 'RDP', 5432: 'PostgreSQL', 5900: 'VNC',
        6379: 'Redis', 8080: 'HTTP-Alt', 8443: 'HTTPS-Alt',
        8888: 'HTTP-Alt', 9090: 'Prometheus', 27017: 'MongoDB',
        11211: 'Memcached', 6443: 'Kubernetes-API', 9200: 'Elasticsearch',
        9300: 'Elasticsearch-Transport', 15672: 'RabbitMQ-Management',
        2181: 'ZooKeeper', 3888: 'ZooKeeper-Election', 9042: 'Cassandra',
        7199: 'JMX', 8983: 'Solr', 5601: 'Kibana',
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
        """Scan ports on the target."""
        hostname = self._resolve_hostname(target)
        if not hostname:
            return {'error': 'Cannot resolve target hostname'}

        timeout = config.get('port_scan_timeout', 3) if config else 3
        ports = self._get_ports(config, deep)

        result = {
            'hostname': hostname,
            'total_scanned': len(ports),
            'open_ports': [],
            'closed_ports': [],
            'filtered_ports': [],
            'scan_time': None,
        }

        start_time = time.time()

        # Scan ports concurrently
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = {
                executor.submit(self._check_port, hostname, port, timeout): port
                for port in ports
            }

            for future in as_completed(futures):
                port = futures[future]
                try:
                    is_open, banner = future.result()
                    if is_open:
                        service = self.SERVICE_PORTS.get(port, 'Unknown')
                        port_info = {
                            'port': port,
                            'state': 'open',
                            'service': service,
                            'banner': banner,
                        }
                        result['open_ports'].append(port_info)
                        result['open_ports'].sort(key=lambda x: x['port'])
                    else:
                        result['closed_ports'].append(port)
                except Exception:
                    result['filtered_ports'].append(port)

        result['scan_time'] = round(time.time() - start_time, 2)

        return result

    def _resolve_hostname(self, target):
        """Resolve target to hostname/IP."""
        if target['type'] == 'ip':
            return target['value']
        elif target['type'] == 'domain':
            return target['value']
        elif target['type'] == 'url':
            return target['metadata'].get('hostname')
        return None

    def _get_ports(self, config, deep):
        """Get list of ports to scan."""
        if config:
            ports = config.get('port_scan_common_ports', [])
        else:
            ports = list(self.SERVICE_PORTS.keys())

        if deep:
            # Add more ports in deep mode
            extra_ports = list(range(1, 1024))  # Well-known ports
            for p in extra_ports:
                if p not in ports:
                    ports.append(p)

        return sorted(set(ports))

    def _check_port(self, hostname, port, timeout):
        """Check if a single port is open."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)

        try:
            result = sock.connect_ex((hostname, port))
            if result == 0:
                # Try to grab banner
                banner = ''
                try:
                    sock.send(b'HEAD / HTTP/1.0\r\nHost: ' +
                              hostname.encode() + b'\r\n\r\n')
                    banner = sock.recv(1024).decode('utf-8', errors='replace')[:200]
                except Exception:
                    pass
                return True, banner
            return False, ''
        except Exception:
            return False, ''
        finally:
            sock.close()
