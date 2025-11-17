"""
Reconnaissance Modules - Information gathering and scanning
MITRE ATT&CK: T1595 (Active Scanning), T1046 (Network Service Discovery)
"""

import nmap
import socket
import logging
from typing import Dict, Any, List
import json
from datetime import datetime
from pathlib import Path

from framework.modules.module_loader import AttackModule

logger = logging.getLogger(__name__)


class PortScanModule(AttackModule):
    """
    Port scanning module
    MITRE ATT&CK: T1046 - Network Service Discovery
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute port scan

        Args:
            params: {
                'target': str - Target IP or hostname
                'ports': str - Port range (e.g., '1-1000', '80,443,22')
                'scan_type': str - Scan type ('quick', 'full', 'stealth')
            }

        Returns:
            Result dictionary
        """
        target = params.get('target')
        ports = params.get('ports', '1-1000')
        scan_type = params.get('scan_type', 'quick')

        self.logger.info(f"Starting port scan on {target}")
        self.logger.info(f"Port range: {ports}")
        self.logger.info(f"Scan type: {scan_type}")

        try:
            # Initialize nmap scanner
            nm = nmap.PortScanner()

            # Determine scan arguments based on type
            scan_args = {
                'quick': '-T4 -F',  # Fast scan, common ports
                'full': '-T4 -p-',  # All ports
                'stealth': '-sS -T2',  # SYN stealth scan, slower
            }.get(scan_type, '-T4')

            # Perform scan
            self.logger.info(f"Executing: nmap {scan_args} -p {ports} {target}")
            scan_result = nm.scan(target, ports, arguments=scan_args)

            # Parse results
            open_ports = []
            if target in nm.all_hosts():
                for proto in nm[target].all_protocols():
                    ports_list = nm[target][proto].keys()
                    for port in sorted(ports_list):
                        port_info = nm[target][proto][port]
                        if port_info['state'] == 'open':
                            open_ports.append({
                                'port': port,
                                'protocol': proto,
                                'service': port_info.get('name', 'unknown'),
                                'state': port_info['state']
                            })

            # Generate artifacts
            artifacts = self._generate_artifacts(target, open_ports, scan_result)

            self.logger.info(f"✓ Scan complete: {len(open_ports)} open ports found")

            return {
                'success': True,
                'open_ports': open_ports,
                'total_ports_scanned': len(ports.split(',')) if ',' in ports else int(ports.split('-')[1]) - int(ports.split('-')[0]) + 1 if '-' in ports else 1,
                'artifacts': artifacts,
                'raw_output': scan_result
            }

        except Exception as e:
            self.logger.error(f"Port scan failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'artifacts': []
            }

    def _generate_artifacts(self, target: str, open_ports: List[Dict], scan_result: Dict) -> List[str]:
        """Generate scan artifacts"""
        artifacts = []

        # Create artifacts directory
        artifacts_dir = Path('./artifacts/reconnaissance')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # Save scan results as JSON
        json_file = artifacts_dir / f'port_scan_{target}_{timestamp}.json'
        with open(json_file, 'w') as f:
            json.dump({
                'target': target,
                'timestamp': datetime.now().isoformat(),
                'open_ports': open_ports,
                'scan_result': scan_result
            }, f, indent=2)
        artifacts.append(str(json_file))

        # Save as text report
        text_file = artifacts_dir / f'port_scan_{target}_{timestamp}.txt'
        with open(text_file, 'w') as f:
            f.write(f"Port Scan Report\n")
            f.write(f"Target: {target}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"\nOpen Ports:\n")
            f.write("-" * 60 + "\n")
            for port_info in open_ports:
                f.write(f"Port {port_info['port']}/{port_info['protocol']}: "
                       f"{port_info['service']} ({port_info['state']})\n")
        artifacts.append(str(text_file))

        return artifacts


class ServiceEnumModule(AttackModule):
    """
    Service enumeration and version detection
    MITRE ATT&CK: T1046 - Network Service Discovery
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enumerate services and versions

        Args:
            params: {
                'target': str - Target IP or hostname
                'ports': List[int] - Ports to enumerate
            }

        Returns:
            Result dictionary
        """
        target = params.get('target')
        ports = params.get('ports', [80, 443, 22, 21, 25])

        self.logger.info(f"Enumerating services on {target}")

        try:
            # Initialize nmap with version detection
            nm = nmap.PortScanner()

            # Service version detection
            port_str = ','.join(str(p) for p in ports)
            scan_result = nm.scan(target, port_str, arguments='-sV -sC')

            services = []
            if target in nm.all_hosts():
                for proto in nm[target].all_protocols():
                    for port in nm[target][proto].keys():
                        port_info = nm[target][proto][port]
                        services.append({
                            'port': port,
                            'protocol': proto,
                            'service': port_info.get('name', 'unknown'),
                            'product': port_info.get('product', ''),
                            'version': port_info.get('version', ''),
                            'extrainfo': port_info.get('extrainfo', ''),
                            'state': port_info['state']
                        })

            # Generate artifacts
            artifacts = self._generate_artifacts(target, services)

            self.logger.info(f"✓ Enumeration complete: {len(services)} services found")

            return {
                'success': True,
                'services': services,
                'artifacts': artifacts
            }

        except Exception as e:
            self.logger.error(f"Service enumeration failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'artifacts': []
            }

    def _generate_artifacts(self, target: str, services: List[Dict]) -> List[str]:
        """Generate enumeration artifacts"""
        artifacts = []
        artifacts_dir = Path('./artifacts/reconnaissance')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = artifacts_dir / f'service_enum_{target}_{timestamp}.txt'

        with open(report_file, 'w') as f:
            f.write(f"Service Enumeration Report\n")
            f.write(f"Target: {target}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n\n")
            f.write("-" * 80 + "\n")

            for svc in services:
                f.write(f"\nPort: {svc['port']}/{svc['protocol']}\n")
                f.write(f"  Service: {svc['service']}\n")
                if svc['product']:
                    f.write(f"  Product: {svc['product']}\n")
                if svc['version']:
                    f.write(f"  Version: {svc['version']}\n")
                if svc['extrainfo']:
                    f.write(f"  Extra Info: {svc['extrainfo']}\n")

        artifacts.append(str(report_file))
        return artifacts


class VulnScanModule(AttackModule):
    """
    Vulnerability scanning module
    MITRE ATT&CK: T1595.002 - Vulnerability Scanning
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Scan for vulnerabilities

        Args:
            params: {
                'target': str - Target IP or hostname
                'intensity': str - Scan intensity ('light', 'normal', 'aggressive')
            }

        Returns:
            Result dictionary
        """
        target = params.get('target')
        intensity = params.get('intensity', 'normal')

        self.logger.info(f"Starting vulnerability scan on {target}")

        try:
            # Initialize nmap with vuln scripts
            nm = nmap.PortScanner()

            # Use nmap NSE scripts for vulnerability detection
            script_args = {
                'light': '--script vuln --script-args vulns.showall',
                'normal': '--script vuln,exploit --script-args vulns.showall',
                'aggressive': '--script vuln,exploit,malware --script-args vulns.showall'
            }.get(intensity, '--script vuln')

            scan_result = nm.scan(target, arguments=f'-sV {script_args}')

            vulnerabilities = self._parse_vuln_results(nm, target)

            # Generate artifacts
            artifacts = self._generate_artifacts(target, vulnerabilities, scan_result)

            self.logger.info(f"✓ Vulnerability scan complete: {len(vulnerabilities)} potential issues found")

            return {
                'success': True,
                'vulnerabilities': vulnerabilities,
                'artifacts': artifacts
            }

        except Exception as e:
            self.logger.error(f"Vulnerability scan failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'artifacts': []
            }

    def _parse_vuln_results(self, nm, target: str) -> List[Dict]:
        """Parse vulnerability scan results"""
        vulns = []

        if target in nm.all_hosts():
            for proto in nm[target].all_protocols():
                for port in nm[target][proto].keys():
                    port_info = nm[target][proto][port]

                    # Check for script results
                    if 'script' in port_info:
                        for script_name, script_output in port_info['script'].items():
                            if 'vuln' in script_name.lower():
                                vulns.append({
                                    'port': port,
                                    'script': script_name,
                                    'output': script_output
                                })

        return vulns

    def _generate_artifacts(self, target: str, vulns: List[Dict], scan_result: Dict) -> List[str]:
        """Generate vulnerability scan artifacts"""
        artifacts = []
        artifacts_dir = Path('./artifacts/reconnaissance')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # JSON report
        json_file = artifacts_dir / f'vuln_scan_{target}_{timestamp}.json'
        with open(json_file, 'w') as f:
            json.dump({
                'target': target,
                'timestamp': datetime.now().isoformat(),
                'vulnerabilities': vulns,
                'scan_result': scan_result
            }, f, indent=2)
        artifacts.append(str(json_file))

        return artifacts


class WebEnumModule(AttackModule):
    """
    Web application enumeration
    MITRE ATT&CK: T1595 - Active Scanning
    """

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enumerate web application

        Args:
            params: {
                'url': str - Target URL
                'wordlist': str - Path to wordlist for directory brute force
            }

        Returns:
            Result dictionary
        """
        url = params.get('url')
        wordlist = params.get('wordlist', None)

        self.logger.info(f"Enumerating web application: {url}")

        try:
            import requests
            from urllib.parse import urljoin

            findings = {
                'url': url,
                'status_code': None,
                'headers': {},
                'server': None,
                'technologies': [],
                'directories': []
            }

            # Basic HTTP request
            response = requests.get(url, timeout=10, verify=False)
            findings['status_code'] = response.status_code
            findings['headers'] = dict(response.headers)
            findings['server'] = response.headers.get('Server', 'Unknown')

            # Detect technologies
            findings['technologies'] = self._detect_technologies(response)

            # Common directory enumeration (limited for safety)
            common_dirs = ['admin', 'login', 'wp-admin', 'phpmyadmin', 'backup']
            for directory in common_dirs[:5]:  # Limit to 5 for safety
                dir_url = urljoin(url, directory)
                try:
                    r = requests.get(dir_url, timeout=5, verify=False)
                    if r.status_code < 400:
                        findings['directories'].append({
                            'path': directory,
                            'status': r.status_code
                        })
                except:
                    pass

            # Generate artifacts
            artifacts = self._generate_artifacts(url, findings)

            self.logger.info(f"✓ Web enumeration complete")

            return {
                'success': True,
                'findings': findings,
                'artifacts': artifacts
            }

        except Exception as e:
            self.logger.error(f"Web enumeration failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'artifacts': []
            }

    def _detect_technologies(self, response) -> List[str]:
        """Detect web technologies"""
        technologies = []

        headers = response.headers
        content = response.text[:5000]  # First 5KB

        # Check headers
        if 'X-Powered-By' in headers:
            technologies.append(headers['X-Powered-By'])

        # Check content for common patterns
        patterns = {
            'WordPress': 'wp-content',
            'Joomla': 'Joomla',
            'Drupal': 'Drupal',
            'PHP': '<?php',
            'ASP.NET': 'asp.net'
        }

        for tech, pattern in patterns.items():
            if pattern in content:
                technologies.append(tech)

        return list(set(technologies))

    def _generate_artifacts(self, url: str, findings: Dict) -> List[str]:
        """Generate web enumeration artifacts"""
        artifacts = []
        artifacts_dir = Path('./artifacts/reconnaissance')
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_url = url.replace('://', '_').replace('/', '_')

        json_file = artifacts_dir / f'web_enum_{safe_url}_{timestamp}.json'
        with open(json_file, 'w') as f:
            json.dump(findings, f, indent=2)
        artifacts.append(str(json_file))

        return artifacts
