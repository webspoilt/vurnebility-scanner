"""
Report generation service for creating PDF vulnerability reports
"""

import os
from datetime import datetime
from sqlalchemy.orm import Session
from models import Scan, Vulnerability, User
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import io
import logging

logger = logging.getLogger(__name__)

def generate_pdf_report(scan_id: int, db: Session) -> str:
    """Generate PDF report for a scan"""
    
    # Create reports directory if it doesn't exist
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)
    
    # Get scan data
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise ValueError(f"Scan {scan_id} not found")
    
    user = db.query(User).filter(User.id == scan.user_id).first()
    vulnerabilities = db.query(Vulnerability).filter(
        Vulnerability.scan_id == scan_id
    ).all()
    
    # Generate filename
    filename = f"scan_report_{scan_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(reports_dir, filename)
    
    # Create PDF
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    normal_style = styles['Normal']
    
    # Add title
    story.append(Paragraph("Vulnerability Scan Report", title_style))
    story.append(Spacer(1, 20))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", heading_style))
    
    # Summary table - handle Enum status properly
    status_str = scan.status.value if hasattr(scan.status, 'value') else str(scan.status)
    summary_data = [
        ['Scan ID', str(scan.id)],
        ['Target URL', scan.target_url],
        ['Scan Status', status_str.title()],
        ['Scan Date', scan.created_at.strftime('%Y-%m-%d %H:%M:%S')],
        ['Duration', f"{scan.scan_duration or 0} seconds"],
        ['Total Vulnerabilities', str(scan.total_vulnerabilities)],
        ['Critical Severity', str(getattr(scan, 'critical_vulnerabilities', 0))],
        ['High Severity', str(scan.high_vulnerabilities)],
        ['Medium Severity', str(scan.medium_vulnerabilities)],
        ['Low Severity', str(scan.low_vulnerabilities)],
        ['Scanned By', user.username if user else 'Unknown']
    ]
    
    summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (0, 0), (0, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Risk Assessment
    story.append(Paragraph("Risk Assessment", heading_style))
    
    if scan.total_vulnerabilities == 0:
        story.append(Paragraph("No vulnerabilities were detected during this scan.", normal_style))
    else:
        # Calculate risk level based on vulnerability severity
        critical_count = getattr(scan, 'critical_vulnerabilities', 0)
        if critical_count > 0:
            risk_level = "CRITICAL"
        elif scan.high_vulnerabilities > 0:
            risk_level = "HIGH"
        elif scan.medium_vulnerabilities > 3:
            risk_level = "HIGH"
        elif scan.medium_vulnerabilities > 0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        risk_color = colors.darkred if risk_level == "CRITICAL" else \
                    colors.red if risk_level == "HIGH" else \
                    colors.orange if risk_level == "MEDIUM" else colors.green

        risk_style = ParagraphStyle(
            'RiskLevel',
            parent=normal_style,
            textColor=risk_color,
            fontSize=14,
            spaceAfter=12
        )

        story.append(Paragraph(f"<b>Overall Risk Level: {risk_level}</b>", risk_style))

        if critical_count > 0:
            story.append(Paragraph("URGENT: This scan detected critical-severity vulnerabilities that require immediate remediation.", normal_style))
        elif scan.high_vulnerabilities > 0:
            story.append(Paragraph("This scan detected high-severity vulnerabilities that require immediate attention.", normal_style))
        elif scan.medium_vulnerabilities > 0:
            story.append(Paragraph("This scan detected medium-severity vulnerabilities that should be addressed soon.", normal_style))
        else:
            story.append(Paragraph("This scan only detected low-severity issues that should be reviewed.", normal_style))
    
    story.append(Spacer(1, 20))
    
    # Detailed Findings
    story.append(Paragraph("Detailed Findings", heading_style))
    
    if not vulnerabilities:
        story.append(Paragraph("No vulnerabilities were found.", normal_style))
    else:
        # Group vulnerabilities by severity
        severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        vulnerabilities.sort(key=lambda x: severity_order.get(x.severity.value, 4))
        
        current_severity = None
        
        for vuln in vulnerabilities:
            # Add severity header
            if vuln.severity.value != current_severity:
                current_severity = vuln.severity.value
                severity_style = ParagraphStyle(
                    'SeverityHeader',
                    parent=styles['Heading3'],
                    fontSize=14,
                    spaceAfter=8,
                    textColor=colors.darkred if current_severity in ['high', 'critical'] else colors.darkorange
                )
                story.append(Paragraph(f"{current_severity.upper()} SEVERITY VULNERABILITIES", severity_style))
            
            # Vulnerability details
            vuln_style = ParagraphStyle(
                'VulnTitle',
                parent=styles['Heading4'],
                fontSize=12,
                spaceAfter=6
            )
            
            story.append(Paragraph(f"{vuln.title}", vuln_style))
            
            # Vulnerability description
            story.append(Paragraph(f"<b>Description:</b> {vuln.description}", normal_style))
            
            if vuln.proof_of_concept:
                story.append(Paragraph(f"<b>Proof of Concept:</b> {vuln.proof_of_concept}", normal_style))
            
            if vuln.impact:
                story.append(Paragraph(f"<b>Impact:</b> {vuln.impact}", normal_style))
            
            if vuln.url_affected:
                story.append(Paragraph(f"<b>Affected URL:</b> {vuln.url_affected}", normal_style))
            
            if vuln.parameter_affected:
                story.append(Paragraph(f"<b>Affected Parameter:</b> {vuln.parameter_affected}", normal_style))
            
            if vuln.remediation:
                story.append(Paragraph(f"<b>Remediation:</b> {vuln.remediation}", normal_style))
            
            story.append(Spacer(1, 10))
    
    # Recommendations
    story.append(Paragraph("Recommendations", heading_style))
    
    recommendations = [
        "Address high-severity vulnerabilities immediately to prevent potential attacks.",
        "Implement proper input validation and sanitization for all user inputs.",
        "Use parameterized queries to prevent SQL injection attacks.",
        "Implement Content Security Policy (CSP) to mitigate XSS attacks.",
        "Enable security headers like HSTS, X-Frame-Options, and X-XSS-Protection.",
        "Regularly update and patch all software and dependencies.",
        "Conduct regular security assessments and penetration testing.",
        "Train development team on secure coding practices."
    ]
    
    for rec in recommendations:
        story.append(Paragraph(f"• {rec}", normal_style))
        story.append(Spacer(1, 6))
    
    # Footer
    story.append(Spacer(1, 30))
    footer_style = ParagraphStyle(
        'Footer',
        parent=normal_style,
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.grey
    )
    
    story.append(Paragraph(
        f"Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
        f"Vulnerability Scanner v1.0 | Confidential",
        footer_style
    ))
    
    # Build PDF
    try:
        doc.build(story)
        logger.info(f"PDF report generated: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Error generating PDF report: {str(e)}")
        raise

def generate_json_report(scan_id: int, db: Session) -> dict:
    """Generate JSON report data for API responses"""
    
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if not scan:
        raise ValueError(f"Scan {scan_id} not found")
    
    user = db.query(User).filter(User.id == scan.user_id).first()
    vulnerabilities = db.query(Vulnerability).filter(
        Vulnerability.scan_id == scan_id
    ).all()
    
    # Convert vulnerabilities to dict
    vulns_data = []
    for vuln in vulnerabilities:
        vuln_dict = {
            'id': vuln.id,
            'type': vuln.vulnerability_type,
            'severity': vuln.severity.value,
            'title': vuln.title,
            'description': vuln.description,
            'url_affected': vuln.url_affected,
            'parameter_affected': vuln.parameter_affected,
            'payload_used': vuln.payload_used,
            'remediation': vuln.remediation,
            'confidence_score': vuln.confidence_score,
            'created_at': vuln.created_at.isoformat()
        }
        vulns_data.append(vuln_dict)
    
    report_data = {
        'scan': {
            'id': scan.id,
            'target_url': scan.target_url,
            'status': scan.status.value,
            'created_at': scan.created_at.isoformat(),
            'completed_at': scan.completed_at.isoformat() if scan.completed_at else None,
            'scan_duration': scan.scan_duration,
            'total_vulnerabilities': scan.total_vulnerabilities,
            'high_vulnerabilities': scan.high_vulnerabilities,
            'medium_vulnerabilities': scan.medium_vulnerabilities,
            'low_vulnerabilities': scan.low_vulnerabilities,
            'user': {
                'username': user.username if user else 'Unknown',
                'email': user.email if user else 'Unknown'
            }
        },
        'vulnerabilities': vulns_data,
        'generated_at': datetime.now().isoformat()
    }
    
    return report_data