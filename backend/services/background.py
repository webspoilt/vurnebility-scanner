"""
Background task service for processing vulnerability scans
"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import logging
import json
from models import Scan, ScanStatus, Vulnerability, SeverityLevel, ScanLog
from scanner.engine import VulnerabilityScanner
from database import SessionLocal

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def log_scan_message(db: Session, scan_id: int, level: str, message: str):
    """Add a log message to the scan log"""
    try:
        log_entry = ScanLog(
            scan_id=scan_id,
            level=level,
            message=message
        )
        db.add(log_entry)
        db.commit()
    except Exception as e:
        logger.error(f"Failed to log message for scan {scan_id}: {str(e)}")

def update_scan_progress(db: Session, scan_id: int, progress: int, status: ScanStatus = None):
    """Update scan progress and optionally status"""
    try:
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan:
            scan.progress = progress
            if status:
                scan.status = status
            db.commit()
            db.refresh(scan)
    except Exception as e:
        logger.error(f"Failed to update scan progress for scan {scan_id}: {str(e)}")

def process_scan_background(scan_id: int, target_url: str, scan_types: str, db: Session = None):
    """Process vulnerability scan in background"""
    if db is None:
        db = SessionLocal()
    
    try:
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if not scan:
            logger.error(f"Scan {scan_id} not found")
            return
        
        # Update scan status
        scan.status = ScanStatus.RUNNING
        scan.started_at = datetime.utcnow()
        db.commit()
        
        log_scan_message(db, scan_id, "INFO", f"Starting vulnerability scan for {target_url}")
        update_scan_progress(db, scan_id, 10)
        
        # Initialize scanner
        scanner = VulnerabilityScanner()
        
        # Parse scan types
        scan_types_dict = {}
        if scan_types:
            try:
                scan_types_dict = json.loads(scan_types)
            except json.JSONDecodeError:
                logger.error(f"Invalid scan types format for scan {scan_id}")
                scan_types_dict = {}
        
        # Prepare scan parameters
        scan_config = {
            'target_url': target_url,
            'scan_types': scan_types_dict,
            'scan_id': scan_id
        }
        
        log_scan_message(db, scan_id, "INFO", "Initializing vulnerability scanner")
        update_scan_progress(db, scan_id, 20)
        
        # Perform vulnerability scans
        vulnerabilities_found = []
        total_scans = len([st for st, enabled in scan_types_dict.items() if enabled])
        completed_scans = 0
        
        for scan_type, enabled in scan_types_dict.items():
            if not enabled:
                continue
                
            log_scan_message(db, scan_id, "INFO", f"Running {scan_type} scan")
            update_scan_progress(db, scan_id, 20 + (completed_scans * 60 // max(total_scans, 1)))
            
            try:
                if scan_type == "sql_injection":
                    vulns = scanner.check_sql_injection(target_url, scan_id)
                elif scan_type == "xss":
                    vulns = scanner.check_xss(target_url, scan_id)
                elif scan_type == "csrf":
                    vulns = scanner.check_csrf(target_url, scan_id)
                elif scan_type == "directory_traversal":
                    vulns = scanner.check_directory_traversal(target_url, scan_id)
                elif scan_type == "security_headers":
                    vulns = scanner.check_security_headers(target_url, scan_id)
                elif scan_type == "ssl_tls":
                    vulns = scanner.check_ssl_tls(target_url, scan_id)
                else:
                    log_scan_message(db, scan_id, "WARNING", f"Unknown scan type: {scan_type}")
                    continue
                
                vulnerabilities_found.extend(vulns)
                log_scan_message(db, scan_id, "INFO", f"Found {len(vulns)} {scan_type} vulnerabilities")

            except Exception as e:
                log_scan_message(db, scan_id, "ERROR", f"Error in {scan_type} scan: {str(e)}")

            completed_scans += 1

        # Update scan with results
        update_scan_progress(db, scan_id, 90)

        # Save vulnerabilities to database
        for vuln_data in vulnerabilities_found:
            severity_map = {
                'critical': SeverityLevel.CRITICAL,
                'high': SeverityLevel.HIGH,
                'medium': SeverityLevel.MEDIUM,
                'low': SeverityLevel.LOW,
                'info': SeverityLevel.INFO
            }
            severity = severity_map.get(vuln_data.get('severity', 'low'), SeverityLevel.LOW)

            db_vuln = Vulnerability(
                scan_id=scan_id,
                vulnerability_type=vuln_data.get('type', 'unknown'),
                severity=severity,
                title=vuln_data.get('title', 'Unknown Vulnerability'),
                description=vuln_data.get('description', ''),
                proof_of_concept=vuln_data.get('proof_of_concept'),
                remediation=vuln_data.get('remediation'),
                url_affected=vuln_data.get('url_affected'),
                parameter_affected=vuln_data.get('parameter_affected'),
                payload_used=vuln_data.get('payload_used'),
                confidence_score=vuln_data.get('confidence_score', 0)
            )
            db.add(db_vuln)

        db.commit()

        # Calculate severity counts
        critical_count = sum(1 for v in vulnerabilities_found if v.get('severity') == 'critical')
        high_count = sum(1 for v in vulnerabilities_found if v.get('severity') == 'high')
        medium_count = sum(1 for v in vulnerabilities_found if v.get('severity') == 'medium')
        low_count = sum(1 for v in vulnerabilities_found if v.get('severity') == 'low')

        # Update scan summary
        scan.total_vulnerabilities = len(vulnerabilities_found)
        scan.critical_vulnerabilities = critical_count
        scan.high_vulnerabilities = high_count
        scan.medium_vulnerabilities = medium_count
        scan.low_vulnerabilities = low_count
        scan.status = ScanStatus.COMPLETED
        scan.completed_at = datetime.utcnow()
        
        # Calculate scan duration
        if scan.started_at:
            duration = (scan.completed_at - scan.started_at).total_seconds()
            scan.scan_duration = int(duration)
        
        db.commit()
        
        log_scan_message(db, scan_id, "INFO", f"Scan completed. Found {len(vulnerabilities_found)} total vulnerabilities")
        update_scan_progress(db, scan_id, 100)
        
    except Exception as e:
        logger.error(f"Error processing scan {scan_id}: {str(e)}")
        
        # Update scan with error
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan:
            scan.status = ScanStatus.FAILED
            scan.error_message = str(e)
            scan.completed_at = datetime.utcnow()
            db.commit()
        
        log_scan_message(db, scan_id, "ERROR", f"Scan failed: {str(e)}")
    
    finally:
        if db:
            db.close()

def schedule_scan_cleanup(retention_days: int = 30):
    """
    Schedule cleanup of old completed scans and logs.
    This would be called by a cron job or similar scheduler.

    Args:
        retention_days: Number of days to retain logs (default: 30)
    """
    db = SessionLocal()
    try:
        # Delete logs older than retention_days using timedelta for correct date calculation
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        cutoff_date = cutoff_date.replace(hour=0, minute=0, second=0, microsecond=0)

        old_logs = db.query(ScanLog).filter(ScanLog.timestamp < cutoff_date)
        log_count = old_logs.count()
        old_logs.delete(synchronize_session=False)

        db.commit()

        logger.info(f"Cleaned up {log_count} old scan logs (older than {retention_days} days)")

    except Exception as e:
        db.rollback()
        logger.error(f"Error during scan cleanup: {str(e)}")
    finally:
        db.close()