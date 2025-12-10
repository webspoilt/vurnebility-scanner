import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from 'react-query';
import { scansAPI } from '../services/api';
import toast from 'react-hot-toast';
import { 
  Play, 
  Globe, 
  Shield, 
  Search, 
  Lock, 
  FileText, 
  Eye,
  CheckCircle,
  AlertCircle
} from 'lucide-react';

const NewScan = () => {
  const [formData, setFormData] = useState({
    target_url: '',
    scan_types: {
      sql_injection: true,
      xss: true,
      csrf: true,
      directory_traversal: false,
      security_headers: true,
      ssl_tls: true
    }
  });
  const [isValidating, setIsValidating] = useState(false);

  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const createScanMutation = useMutation(scansAPI.createScan, {
    onSuccess: (data) => {
      toast.success('Scan started successfully!');
      queryClient.invalidateQueries('recent-scans');
      queryClient.invalidateQueries('all-scans');
      navigate(`/scan/${data.data.id}`);
    },
    onError: (error) => {
      const message = error.response?.data?.detail || 'Failed to start scan';
      toast.error(message);
    }
  });

  const validateUrl = (url) => {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
  };

  const handleUrlChange = (e) => {
    const url = e.target.value;
    setFormData({
      ...formData,
      target_url: url
    });
  };

  const handleScanTypeChange = (type) => {
    setFormData({
      ...formData,
      scan_types: {
        ...formData.scan_types,
        [type]: !formData.scan_types[type]
      }
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Basic validation
    if (!formData.target_url) {
      toast.error('Please enter a target URL');
      return;
    }

    if (!validateUrl(formData.target_url)) {
      toast.error('Please enter a valid URL (including http:// or https://)');
      return;
    }

    // Validate that at least one scan type is selected
    const selectedTypes = Object.entries(formData.scan_types)
      .filter(([_, enabled]) => enabled)
      .map(([type, _]) => type);
    
    if (selectedTypes.length === 0) {
      toast.error('Please select at least one scan type');
      return;
    }

    setIsValidating(true);
    
    // Simulate URL validation
    try {
      const response = await fetch(formData.target_url, { 
        method: 'HEAD',
        mode: 'no-cors'
      });
    } catch (error) {
      // Network errors are expected due to CORS, this is normal
    }
    
    setIsValidating(false);

    // Submit the scan
    createScanMutation.mutate({
      target_url: formData.target_url,
      scan_types: JSON.stringify(formData.scan_types)
    });
  };

  const scanTypes = [
    {
      id: 'sql_injection',
      name: 'SQL Injection',
      description: 'Test for SQL injection vulnerabilities in input fields and parameters',
      icon: Search,
      category: 'Injection',
      severity: 'high'
    },
    {
      id: 'xss',
      name: 'Cross-Site Scripting (XSS)',
      description: 'Detect reflected and stored XSS vulnerabilities in web pages',
      icon: Eye,
      category: 'Client-Side',
      severity: 'medium'
    },
    {
      id: 'csrf',
      name: 'Cross-Site Request Forgery (CSRF)',
      description: 'Check for missing CSRF protection on state-changing operations',
      icon: Lock,
      category: 'Server-Side',
      severity: 'medium'
    },
    {
      id: 'directory_traversal',
      name: 'Directory Traversal',
      description: 'Test for file path traversal vulnerabilities',
      icon: FileText,
      category: 'Server-Side',
      severity: 'high'
    },
    {
      id: 'security_headers',
      name: 'Security Headers',
      description: 'Analyze HTTP security headers and configuration',
      icon: Shield,
      category: 'Configuration',
      severity: 'low'
    },
    {
      id: 'ssl_tls',
      name: 'SSL/TLS Configuration',
      description: 'Check SSL/TLS certificate and protocol configuration',
      icon: Lock,
      category: 'Configuration',
      severity: 'high'
    }
  ];

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high':
        return 'text-danger-400 bg-danger-900/30';
      case 'medium':
        return 'text-warning-400 bg-warning-900/30';
      case 'low':
        return 'text-success-400 bg-success-900/30';
      default:
        return 'text-gray-400 bg-gray-900/30';
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          New Vulnerability Scan
        </h1>
        <p className="text-gray-400">
          Configure and launch a comprehensive security scan on your target web application
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* Target URL */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <Globe className="h-5 w-5 mr-2 text-primary-400" />
              Target Configuration
            </h2>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <div>
                <label htmlFor="target_url" className="block text-sm font-medium text-gray-300 mb-2">
                  Target URL *
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                    <Globe className="h-5 w-5 text-gray-400" />
                  </div>
                  <input
                    type="url"
                    id="target_url"
                    className="input pl-10"
                    placeholder="https://example.com or http://example.com"
                    value={formData.target_url}
                    onChange={handleUrlChange}
                    required
                  />
                </div>
                <p className="mt-1 text-sm text-gray-400">
                  Enter the full URL including protocol (http:// or https://)
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Scan Types */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <Shield className="h-5 w-5 mr-2 text-primary-400" />
              Scan Types
            </h2>
            <p className="text-sm text-gray-400 mt-1">
              Select the types of vulnerability scans to perform
            </p>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {scanTypes.map((scanType) => {
                const Icon = scanType.icon;
                const isEnabled = formData.scan_types[scanType.id];
                
                return (
                  <div
                    key={scanType.id}
                    className={`p-4 rounded-lg border cursor-pointer transition-all duration-200 ${
                      isEnabled
                        ? 'border-primary-500 bg-primary-900/20'
                        : 'border-gray-700 hover:border-gray-600'
                    }`}
                    onClick={() => handleScanTypeChange(scanType.id)}
                  >
                    <div className="flex items-start space-x-3">
                      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                        isEnabled ? 'bg-primary-900/30' : 'bg-gray-700'
                      }`}>
                        <Icon className={`h-5 w-5 ${
                          isEnabled ? 'text-primary-400' : 'text-gray-400'
                        }`} />
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between">
                          <h3 className={`font-medium ${
                            isEnabled ? 'text-white' : 'text-gray-300'
                          }`}>
                            {scanType.name}
                          </h3>
                          <div className="flex items-center space-x-2">
                            <span className={`text-xs px-2 py-1 rounded-full ${getSeverityColor(scanType.severity)}`}>
                              {scanType.severity}
                            </span>
                            {isEnabled ? (
                              <CheckCircle className="h-5 w-5 text-primary-400" />
                            ) : (
                              <div className="w-5 h-5 rounded-full border-2 border-gray-600"></div>
                            )}
                          </div>
                        </div>
                        <p className="text-sm text-gray-400 mt-1">
                          {scanType.description}
                        </p>
                        <p className="text-xs text-gray-500 mt-1">
                          Category: {scanType.category}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Scan Information */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <AlertCircle className="h-5 w-5 mr-2 text-warning-400" />
              Important Information
            </h2>
          </div>
          <div className="card-body">
            <div className="bg-warning-900/20 border border-warning-600/30 rounded-lg p-4">
              <div className="flex items-start space-x-3">
                <AlertCircle className="h-5 w-5 text-warning-400 mt-0.5" />
                <div className="space-y-2">
                  <h3 className="text-warning-400 font-medium">Legal Notice</h3>
                  <ul className="text-sm text-gray-300 space-y-1">
                    <li>• Only scan web applications that you own or have explicit permission to test</li>
                    <li>• Unauthorized scanning may be illegal in your jurisdiction</li>
                    <li>• This tool is for educational and legitimate security testing purposes only</li>
                    <li>• The tool performs aggressive testing that may trigger security systems</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <div className="flex justify-end space-x-4">
          <button
            type="button"
            onClick={() => navigate('/dashboard')}
            className="btn-secondary"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={createScanMutation.isLoading || isValidating}
            className="btn-primary flex items-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {(createScanMutation.isLoading || isValidating) ? (
              <div className="spinner w-5 h-5"></div>
            ) : (
              <Play className="h-5 w-5" />
            )}
            <span>
              {createScanMutation.isLoading || isValidating ? 'Starting...' : 'Start Scan'}
            </span>
          </button>
        </div>
      </form>
    </div>
  );
};

export default NewScan;