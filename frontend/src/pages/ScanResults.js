import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { scansAPI, downloadFile } from '../services/api';
import { 
  ArrowLeft, 
  Download, 
  Clock, 
  AlertTriangle,
  CheckCircle,
  XCircle,
  ExternalLink,
  Shield,
  TrendingUp
} from 'lucide-react';
import { format } from 'date-fns';

const ScanResults = () => {
  const { id } = useParams();
  const scanId = parseInt(id);

  const { data: scan, isLoading: scanLoading } = useQuery(
    ['scan', scanId],
    () => scansAPI.getScan(scanId),
    { refetchInterval: 5000 } // Refetch every 5 seconds to show progress
  );

  const { data: vulnerabilities, isLoading: vulnLoading } = useQuery(
    ['scan-vulnerabilities', scanId],
    () => scansAPI.getScanVulnerabilities(scanId),
    { enabled: !!scan?.data && scan.data.status === 'completed' }
  );

  const handleDownloadReport = async () => {
    try {
      const response = await scansAPI.downloadReport(scanId);
      downloadFile(response.data, `scan_report_${scanId}.pdf`);
    } catch (error) {
      console.error('Download failed:', error);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-8 w-8 text-success-400" />;
      case 'running':
        return <div className="spinner w-8 h-8"></div>;
      case 'failed':
        return <XCircle className="h-8 w-8 text-danger-400" />;
      default:
        return <Clock className="h-8 w-8 text-warning-400" />;
    }
  };

  const getStatusBadge = (status) => {
    const baseClasses = "badge text-sm px-3 py-1";
    switch (status) {
      case 'completed':
        return `${baseClasses} badge-success`;
      case 'running':
        return `${baseClasses} status-running`;
      case 'pending':
        return `${baseClasses} status-pending`;
      case 'failed':
        return `${baseClasses} status-failed`;
      default:
        return `${baseClasses} status-cancelled`;
    }
  };

  const getSeverityBadge = (severity) => {
    const baseClasses = "badge text-xs px-2 py-1";
    switch (severity.toLowerCase()) {
      case 'critical':
        return `${baseClasses} severity-critical`;
      case 'high':
        return `${baseClasses} severity-high`;
      case 'medium':
        return `${baseClasses} severity-medium`;
      case 'low':
        return `${baseClasses} severity-low`;
      default:
        return `${baseClasses} badge-info`;
    }
  };

  const formatDuration = (seconds) => {
    if (!seconds) return 'N/A';
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return minutes > 0 ? `${minutes}m ${remainingSeconds}s` : `${remainingSeconds}s`;
  };

  if (scanLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex items-center justify-center h-64">
          <div className="spinner"></div>
        </div>
      </div>
    );
  }

  if (!scan?.data) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-white mb-4">Scan not found</h1>
          <Link to="/dashboard" className="btn-primary">
            Return to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const scanData = scan.data;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <Link
          to="/history"
          className="inline-flex items-center text-gray-400 hover:text-white mb-4"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to History
        </Link>
        
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">
              Vulnerability Scan Results
            </h1>
            <p className="text-gray-400">
              {scanData.target_url}
            </p>
          </div>
          
          {scanData.status === 'completed' && (
            <button
              onClick={handleDownloadReport}
              className="btn-primary flex items-center space-x-2"
            >
              <Download className="h-4 w-4" />
              <span>Download PDF Report</span>
            </button>
          )}
        </div>
      </div>

      {/* Scan Overview */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <div className="card">
            <div className="card-body">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-white">Scan Overview</h2>
                <span className={getStatusBadge(scanData.status)}>
                  {scanData.status}
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <div>
                    <p className="text-sm text-gray-400">Target URL</p>
                    <p className="text-white font-medium flex items-center">
                      {scanData.target_url}
                      <ExternalLink className="h-4 w-4 ml-2" />
                    </p>
                  </div>
                  
                  <div>
                    <p className="text-sm text-gray-400">Started</p>
                    <p className="text-white font-medium">
                      {format(new Date(scanData.created_at), 'MMM dd, yyyy HH:mm:ss')}
                    </p>
                  </div>
                  
                  {scanData.completed_at && (
                    <div>
                      <p className="text-sm text-gray-400">Completed</p>
                      <p className="text-white font-medium">
                        {format(new Date(scanData.completed_at), 'MMM dd, yyyy HH:mm:ss')}
                      </p>
                    </div>
                  )}
                </div>

                <div className="space-y-4">
                  <div>
                    <p className="text-sm text-gray-400">Duration</p>
                    <p className="text-white font-medium">
                      {formatDuration(scanData.scan_duration)}
                    </p>
                  </div>
                  
                  <div>
                    <p className="text-sm text-gray-400">Progress</p>
                    <div className="mt-1">
                      <div className="scan-progress">
                        <div 
                          className="scan-progress-bar" 
                          style={{ width: `${scanData.progress}%` }}
                        ></div>
                      </div>
                      <p className="text-xs text-gray-400 mt-1">
                        {scanData.progress}% complete
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Vulnerability Summary */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <TrendingUp className="h-5 w-5 mr-2 text-primary-400" />
              Vulnerabilities Found
            </h2>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <div className="text-center">
                <p className="text-3xl font-bold text-white mb-1">
                  {scanData.total_vulnerabilities}
                </p>
                <p className="text-sm text-gray-400">Total Issues</p>
              </div>

              <div className="space-y-2">
                {scanData.high_vulnerabilities > 0 && (
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-300">High Severity</span>
                    <span className="badge badge-danger text-sm">
                      {scanData.high_vulnerabilities}
                    </span>
                  </div>
                )}
                
                {scanData.medium_vulnerabilities > 0 && (
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-300">Medium Severity</span>
                    <span className="badge badge-warning text-sm">
                      {scanData.medium_vulnerabilities}
                    </span>
                  </div>
                )}
                
                {scanData.low_vulnerabilities > 0 && (
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-300">Low Severity</span>
                    <span className="badge badge-info text-sm">
                      {scanData.low_vulnerabilities}
                    </span>
                  </div>
                )}
              </div>

              {scanData.total_vulnerabilities === 0 && scanData.status === 'completed' && (
                <div className="text-center py-4">
                  <Shield className="h-12 w-12 text-success-400 mx-auto mb-2" />
                  <p className="text-success-400 font-medium">No vulnerabilities found!</p>
                  <p className="text-sm text-gray-400">Your application appears secure.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Vulnerabilities List */}
      {scanData.status === 'completed' && (
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Detailed Findings</h2>
          </div>
          <div className="card-body">
            {vulnLoading ? (
              <div className="flex items-center justify-center py-8">
                <div className="spinner"></div>
              </div>
            ) : !vulnerabilities?.data || vulnerabilities.data.length === 0 ? (
              <div className="text-center py-8">
                <CheckCircle className="h-12 w-12 text-success-400 mx-auto mb-4" />
                <p className="text-gray-400">No vulnerabilities were found in this scan.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {vulnerabilities.data.map((vuln) => (
                  <div
                    key={vuln.id}
                    className="border border-gray-700 rounded-lg p-4 hover:border-gray-600 transition-colors"
                  >
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-2">
                          <h3 className="font-medium text-white">{vuln.title}</h3>
                          <span className={getSeverityBadge(vuln.severity)}>
                            {vuln.severity}
                          </span>
                        </div>
                        <p className="text-sm text-gray-400 mb-2">
                          {vuln.description}
                        </p>
                        
                        {vuln.url_affected && (
                          <p className="text-sm text-gray-300">
                            <span className="font-medium">Affected URL:</span> {vuln.url_affected}
                          </p>
                        )}
                        
                        {vuln.parameter_affected && (
                          <p className="text-sm text-gray-300">
                            <span className="font-medium">Parameter:</span> {vuln.parameter_affected}
                          </p>
                        )}
                      </div>
                    </div>

                    {vuln.proof_of_concept && (
                      <div className="mb-3">
                        <h4 className="text-sm font-medium text-gray-300 mb-1">Proof of Concept</h4>
                        <code className="block bg-gray-800 p-2 rounded text-sm text-gray-300 overflow-x-auto">
                          {vuln.proof_of_concept}
                        </code>
                      </div>
                    )}

                    {vuln.remediation && (
                      <div>
                        <h4 className="text-sm font-medium text-gray-300 mb-1">Remediation</h4>
                        <p className="text-sm text-gray-300">{vuln.remediation}</p>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ScanResults;