"""
Core Vulnerability Scanner Engine
"""

import requests
import re
import ssl
import socket
import urllib.parse
from datetime import datetime
from typing import List, Dict, Any, Optional
import json
import logging
from urllib.parse import urlparse, urljoin
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VulnerabilityScanner:
    """Main vulnerability scanner engine"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'VulnScanner/1.0 (Security Assessment Tool)'
        })
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def _log_vulnerability(self, scan_id: int, vuln_data: Dict[str, Any]):
        """Log vulnerability data (placeholder for database logging)"""
        logger.info(f"Scan {scan_id}: Found {vuln_data.get('type', 'Unknown')} vulnerability")
    
    def _make_request(self, url: str, method: str = 'GET', data: Dict = None, 
                     headers: Dict = None, timeout: int = 10) -> requests.Response:
        """Make HTTP request with error handling"""
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, headers=headers, timeout=timeout)
            elif method.upper() == 'POST':
                response = self.session.post(url, data=data, headers=headers, timeout=timeout)
            else:
                response = self.session.request(method, url, data=data, headers=headers, timeout=timeout)
            
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {str(e)}")
            return None
    
    def check_sql_injection(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check for SQL injection vulnerabilities"""
        vulnerabilities = []
        
        logger.info(f"Starting SQL injection scan for {target_url}")
        
        # SQL injection payloads
        sql_payloads = [
            "' OR '1'='1",
            "' OR 1=1--",
            "'; DROP TABLE users;--",
            "' UNION SELECT NULL--",
            "1' OR '1'='1",
            "admin'--",
            "admin' OR '1'='1'/*",
            "' OR 'a'='a",
            "') OR ('1'='1",
            "1' OR '1'='1' OR '1'='1"
        ]
        
        # Common parameters to test
        params_to_test = ['id', 'user', 'search', 'query', 'page', 'category', 'product']
        
        try:
            # First, get the target URL and identify parameters
            response = self._make_request(target_url)
            if not response:
                return vulnerabilities
            
            # Parse URL and identify parameters
            parsed_url = urlparse(target_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
            query_params = dict(urllib.parse.parse_qsl(parsed_url.query))
            
            # Test URL parameters
            for param in params_to_test:
                if param in query_params or not query_params:  # Test all params or create new ones
                    for payload in sql_payloads:
                        # Test in URL parameters
                        test_params = query_params.copy()
                        test_params[param] = payload
                        
                        query_string = urllib.parse.urlencode(test_params)
                        test_url = f"{base_url}?{query_string}"
                        
                        response = self._make_request(test_url)
                        if response and self._is_sql_error(response.text):
                            vuln = {
                                'type': 'sql_injection',
                                'severity': 'high',
                                'title': 'SQL Injection Vulnerability',
                                'description': f'Potential SQL injection detected in parameter "{param}"',
                                'url_affected': test_url,
                                'parameter_affected': param,
                                'payload_used': payload,
                                'proof_of_concept': f'URL: {test_url}',
                                'remediation': 'Use parameterized queries and input validation',
                                'confidence_score': 80
                            }
                            vulnerabilities.append(vuln)
                            if scan_id:
                                self._log_vulnerability(scan_id, vuln)
            
            # Test POST parameters
            for param in params_to_test:
                for payload in sql_payloads:
                    post_data = {param: payload, 'test': '1'}
                    response = self._make_request(target_url, method='POST', data=post_data)
                    
                    if response and self._is_sql_error(response.text):
                        vuln = {
                            'type': 'sql_injection',
                            'severity': 'high',
                            'title': 'SQL Injection Vulnerability (POST)',
                            'description': f'Potential SQL injection detected in POST parameter "{param}"',
                            'url_affected': target_url,
                            'parameter_affected': param,
                            'payload_used': payload,
                            'proof_of_concept': f'POST data: {post_data}',
                            'remediation': 'Use parameterized queries and input validation',
                            'confidence_score': 75
                        }
                        vulnerabilities.append(vuln)
                        if scan_id:
                            self._log_vulnerability(scan_id, vuln)
        
        except Exception as e:
            logger.error(f"SQL injection scan error: {str(e)}")
        
        logger.info(f"SQL injection scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def check_xss(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check for Cross-Site Scripting (XSS) vulnerabilities"""
        vulnerabilities = []
        
        logger.info(f"Starting XSS scan for {target_url}")
        
        # XSS payloads
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '<img src=x onerror=alert("XSS")>',
            '"><script>alert("XSS")</script>',
            "javascript:alert('XSS')",
            '<svg onload=alert("XSS")>',
            '<iframe src="javascript:alert(`XSS`)">',
            "';alert('XSS');//",
            '<%2Fscript%3E%3Cscript%3Ealert%28%22XSS%22%29%3C%2Fscript%3E',
            "</script><script>alert('XSS')</script>"
        ]
        
        # Common parameters to test
        params_to_test = ['search', 'q', 'query', 'name', 'comment', 'message', 'title']
        
        try:
            # Test GET parameters
            parsed_url = urlparse(target_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
            query_params = dict(urllib.parse.parse_qsl(parsed_url.query))
            
            for param in params_to_test:
                for payload in xss_payloads:
                    test_params = query_params.copy()
                    test_params[param] = payload
                    
                    query_string = urllib.parse.urlencode(test_params)
                    test_url = f"{base_url}?{query_string}"
                    
                    response = self._make_request(test_url)
                    if response and payload in response.text:
                        vuln = {
                            'type': 'xss',
                            'severity': 'medium',
                            'title': 'Cross-Site Scripting (XSS)',
                            'description': f'Potential XSS vulnerability in parameter "{param}"',
                            'url_affected': test_url,
                            'parameter_affected': param,
                            'payload_used': payload,
                            'proof_of_concept': test_url,
                            'remediation': 'Implement proper input validation and output encoding',
                            'confidence_score': 70
                        }
                        vulnerabilities.append(vuln)
                        if scan_id:
                            self._log_vulnerability(scan_id, vuln)
            
            # Test POST parameters
            for param in params_to_test:
                for payload in xss_payloads:
                    post_data = {param: payload, 'submit': '1'}
                    response = self._make_request(target_url, method='POST', data=post_data)
                    
                    if response and payload in response.text:
                        vuln = {
                            'type': 'xss',
                            'severity': 'medium',
                            'title': 'Cross-Site Scripting (XSS) - POST',
                            'description': f'Potential XSS vulnerability in POST parameter "{param}"',
                            'url_affected': target_url,
                            'parameter_affected': param,
                            'payload_used': payload,
                            'proof_of_concept': f'POST data: {post_data}',
                            'remediation': 'Implement proper input validation and output encoding',
                            'confidence_score': 65
                        }
                        vulnerabilities.append(vuln)
                        if scan_id:
                            self._log_vulnerability(scan_id, vuln)
        
        except Exception as e:
            logger.error(f"XSS scan error: {str(e)}")
        
        logger.info(f"XSS scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def check_csrf(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check for Cross-Site Request Forgery (CSRF) vulnerabilities"""
        vulnerabilities = []
        
        logger.info(f"Starting CSRF scan for {target_url}")
        
        try:
            # Get the target page
            response = self._make_request(target_url)
            if not response:
                return vulnerabilities
            
            # Parse HTML to find forms
            soup = BeautifulSoup(response.text, 'html.parser')
            forms = soup.find_all('form')
            
            for form in forms:
                csrf_token = form.find('input', {'name': lambda x: x and 'csrf' in x.lower()})
                form_action = form.get('action', '')
                form_method = form.get('method', 'get').lower()
                
                # Check if form is vulnerable to CSRF
                if not csrf_token and form_method == 'post':
                    # Make a request without proper CSRF token
                    form_inputs = form.find_all(['input', 'textarea', 'select'])
                    form_data = {}
                    
                    for input_tag in form_inputs:
                        name = input_tag.get('name')
                        value = input_tag.get('value', '')
                        input_type = input_tag.get('type', 'text')
                        
                        if name and input_type != 'submit':
                            if input_type == 'checkbox' or input_type == 'radio':
                                form_data[name] = input_tag.get('checked', False)
                            else:
                                form_data[name] = value
                    
                    if form_data:  # Only test if we have form data
                        full_url = urljoin(target_url, form_action)
                        test_response = self._make_request(full_url, method='POST', data=form_data)
                        
                        if test_response and test_response.status_code == 200:
                            vuln = {
                                'type': 'csrf',
                                'severity': 'medium',
                                'title': 'Cross-Site Request Forgery (CSRF)',
                                'description': f'Form at {form_action} missing CSRF protection',
                                'url_affected': full_url,
                                'parameter_affected': 'form_data',
                                'proof_of_concept': f'Form without CSRF token: {form_action}',
                                'remediation': 'Implement CSRF tokens for all state-changing operations',
                                'confidence_score': 60
                            }
                            vulnerabilities.append(vuln)
                            if scan_id:
                                self._log_vulnerability(scan_id, vuln)
        
        except Exception as e:
            logger.error(f"CSRF scan error: {str(e)}")
        
        logger.info(f"CSRF scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def check_directory_traversal(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check for directory traversal vulnerabilities"""
        vulnerabilities = []
        
        logger.info(f"Starting directory traversal scan for {target_url}")
        
        # Directory traversal payloads
        traversal_payloads = [
            '../../../etc/passwd',
            '..\\..\\..\\windows\\system32\\drivers\\etc\\hosts',
            '....//....//....//etc/passwd',
            '..%252f..%252f..%252fetc%252fpasswd',
            '/%2e%2e/%2e%2e/%2e%2e/etc/passwd'
        ]
        
        params_to_test = ['file', 'path', 'page', 'template', 'include', 'doc', 'download']
        
        try:
            parsed_url = urlparse(target_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
            query_params = dict(urllib.parse.parse_qsl(parsed_url.query))
            
            for param in params_to_test:
                for payload in traversal_payloads:
                    test_params = query_params.copy()
                    test_params[param] = payload
                    
                    query_string = urllib.parse.urlencode(test_params)
                    test_url = f"{base_url}?{query_string}"
                    
                    response = self._make_request(test_url)
                    if response:
                        # Check for common file contents that indicate successful traversal
                        sensitive_content = [
                            'root:x:0:0:',
                            '[boot loader]',
                            'The Windows'
                        ]
                        
                        for content in sensitive_content:
                            if content in response.text:
                                vuln = {
                                    'type': 'directory_traversal',
                                    'severity': 'high',
                                    'title': 'Directory Traversal Vulnerability',
                                    'description': f'Potential directory traversal in parameter "{param}"',
                                    'url_affected': test_url,
                                    'parameter_affected': param,
                                    'payload_used': payload,
                                    'proof_of_concept': test_url,
                                    'remediation': 'Validate and sanitize file paths, use whitelisting',
                                    'confidence_score': 85
                                }
                                vulnerabilities.append(vuln)
                                if scan_id:
                                    self._log_vulnerability(scan_id, vuln)
                                break
        
        except Exception as e:
            logger.error(f"Directory traversal scan error: {str(e)}")
        
        logger.info(f"Directory traversal scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def check_security_headers(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check for missing security headers"""
        vulnerabilities = []
        
        logger.info(f"Starting security headers scan for {target_url}")
        
        try:
            response = self._make_request(target_url)
            if not response:
                return vulnerabilities
            
            headers = response.headers
            
            # Security headers to check
            security_headers = {
                'Strict-Transport-Security': {
                    'description': 'HTTP Strict Transport Security',
                    'severity': 'medium',
                    'remediation': 'Add HSTS header to enforce HTTPS'
                },
                'X-Content-Type-Options': {
                    'description': 'X-Content-Type-Options',
                    'severity': 'low',
                    'remediation': 'Add X-Content-Type-Options: nosniff'
                },
                'X-Frame-Options': {
                    'description': 'X-Frame-Options',
                    'severity': 'medium',
                    'remediation': 'Add X-Frame-Options header to prevent clickjacking'
                },
                'X-XSS-Protection': {
                    'description': 'X-XSS-Protection',
                    'severity': 'low',
                    'remediation': 'Add X-XSS-Protection header'
                },
                'Content-Security-Policy': {
                    'description': 'Content Security Policy',
                    'severity': 'high',
                    'remediation': 'Implement CSP to prevent XSS attacks'
                }
            }
            
            for header, info in security_headers.items():
                if header not in headers:
                    vuln = {
                        'type': 'missing_security_header',
                        'severity': info['severity'],
                        'title': f'Missing {info["description"]}',
                        'description': f'The {info["description"]} header is missing',
                        'url_affected': target_url,
                        'parameter_affected': 'response_headers',
                        'remediation': info['remediation'],
                        'confidence_score': 90
                    }
                    vulnerabilities.append(vuln)
                    if scan_id:
                        self._log_vulnerability(scan_id, vuln)
        
        except Exception as e:
            logger.error(f"Security headers scan error: {str(e)}")
        
        logger.info(f"Security headers scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def check_ssl_tls(self, target_url: str, scan_id: int = None) -> List[Dict[str, Any]]:
        """Check SSL/TLS configuration"""
        vulnerabilities = []
        
        logger.info(f"Starting SSL/TLS scan for {target_url}")
        
        try:
            if not target_url.startswith('https://'):
                return vulnerabilities
            
            parsed_url = urlparse(target_url)
            hostname = parsed_url.hostname
            port = parsed_url.port or 443
            
            # Create SSL context
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    protocol = ssock.version()
                    
                    # Check SSL protocol version
                    if protocol in ['SSLv2', 'SSLv3', 'TLSv1', 'TLSv1.0']:
                        vuln = {
                            'type': 'weak_ssl_protocol',
                            'severity': 'high',
                            'title': 'Weak SSL/TLS Protocol',
                            'description': f'Weak SSL/TLS protocol detected: {protocol}',
                            'url_affected': target_url,
                            'parameter_affected': 'ssl_protocol',
                            'remediation': 'Use TLS 1.2 or higher only',
                            'confidence_score': 95
                        }
                        vulnerabilities.append(vuln)
                        if scan_id:
                            self._log_vulnerability(scan_id, vuln)
                    
                    # Check certificate validity
                    if cert:
                        not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                        if not_after < datetime.utcnow():
                            vuln = {
                                'type': 'expired_ssl_certificate',
                                'severity': 'high',
                                'title': 'Expired SSL Certificate',
                                'description': f'SSL certificate expired on {not_after}',
                                'url_affected': target_url,
                                'parameter_affected': 'ssl_certificate',
                                'remediation': 'Renew SSL certificate',
                                'confidence_score': 100
                            }
                            vulnerabilities.append(vuln)
                            if scan_id:
                                self._log_vulnerability(scan_id, vuln)
        
        except Exception as e:
            logger.error(f"SSL/TLS scan error: {str(e)}")
        
        logger.info(f"SSL/TLS scan completed. Found {len(vulnerabilities)} vulnerabilities")
        return vulnerabilities
    
    def _is_sql_error(self, response_text: str) -> bool:
        """Check if response contains SQL error messages"""
        sql_error_patterns = [
            r'sql syntax.*?syntax error',
            r'ora-\d{5}',
            r'microsoft ole db.*?sql server',
            r'mysql_fetch_array',
            r'postgresql.*?error',
            r'pg_syntax.*?error',
            r'warning.*?\Wmysql_',
            r'valid mysql result',
            r'mysqlclient',
            r'sqlite3\.operationalerror',
            r'sqlite3\.databaseerror',
            r'sqlite_master',
            r'postgres.*?error',
            r'Warning.*?\Wpg_',
            r'valid postgresql result',
            r'Npgsql\.',
            r'PostgreSQL query failed',
            r'Pdo_',
            r'odbc sql server driver',
            r'sqlserverdriver',
            r'microsoft jet database engine',
            r'microsoft jet.*?database',
            r'jet database',
            r'database error',
            r'db error',
            r'ora-01756',
            r'quoted string not properly terminated',
            r'num columns do not match',
            r'too few arguments',
            r'table .*? doesn\'t exist',
            r'select command denied',
            r'insert into',
            r'update set',
            r'delete from',
            r'drop table',
            r'alter table',
            r'create table',
            r'index can\'t be null',
            r'column count doesn\'t match value count',
            r'sqlstate',
            r'db2.*?sqlerror',
            r'sqlite.*?error',
            r'error.*?sql',
            r'error.*?database',
            r'connection.*?failed',
            r'login.*?failed',
            r'select.*?failed',
            r'insert.*?failed',
            r'update.*?failed',
            r'delete.*?failed',
            r'drop.*?failed',
            r'create.*?failed',
            r'alter.*?failed'
        ]
        
        response_lower = response_text.lower()
        for pattern in sql_error_patterns:
            if re.search(pattern, response_lower, re.IGNORECASE):
                return True
        
        return False