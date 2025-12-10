import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { scansAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { 
  Plus, 
  Shield, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  BarChart3,
  TrendingUp,
  Zap,
  Globe
} from 'lucide-react';
import { format } from 'date-fns';

const Dashboard = () => {
  const { user } = useAuth();

  const { data: scans, isLoading } = useQuery('recent-scans', () => 
    scansAPI.getScans({ limit: 5 })
  );

  const stats = {
    totalScans: scans?.data?.length || 0,
    completedScans: scans?.data?.filter(s => s.status === 'completed').length || 0,
    runningScans: scans?.data?.filter(s => s.status === 'running').length || 0,
    pendingScans: scans?.data?.filter(s => s.status === 'pending').length || 0,
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-success-400" />;
      case 'running':
        return <Zap className="h-5 w-5 text-primary-400 animate-pulse" />;
      case 'pending':
        return <Clock className="h-5 w-5 text-warning-400" />;
      default:
        return <AlertTriangle className="h-5 w-5 text-danger-400" />;
    }
  };

  const getStatusBadge = (status) => {
    const baseClasses = "badge text-xs";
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

  const quickActions = [
    {
      title: 'New Scan',
      description: 'Start a vulnerability scan on a target URL',
      icon: Plus,
      link: '/new-scan',
      color: 'primary',
    },
    {
      title: 'View History',
      description: 'Browse your previous scan results',
      icon: BarChart3,
      link: '/history',
      color: 'secondary',
    },
    {
      title: 'Documentation',
      description: 'Learn about security best practices',
      icon: Globe,
      link: '#',
      color: 'success',
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          Welcome back, {user?.username}!
        </h1>
        <p className="text-gray-400">
          Monitor and secure your web applications with comprehensive vulnerability scanning
        </p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Total Scans</p>
              <p className="text-2xl font-bold text-white">{stats.totalScans}</p>
            </div>
            <div className="w-12 h-12 bg-primary-900/30 rounded-lg flex items-center justify-center">
              <BarChart3 className="h-6 w-6 text-primary-400" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Completed</p>
              <p className="text-2xl font-bold text-success-400">{stats.completedScans}</p>
            </div>
            <div className="w-12 h-12 bg-success-900/30 rounded-lg flex items-center justify-center">
              <CheckCircle className="h-6 w-6 text-success-400" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Running</p>
              <p className="text-2xl font-bold text-primary-400">{stats.runningScans}</p>
            </div>
            <div className="w-12 h-12 bg-primary-900/30 rounded-lg flex items-center justify-center">
              <Zap className="h-6 w-6 text-primary-400 animate-pulse" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Pending</p>
              <p className="text-2xl font-bold text-warning-400">{stats.pendingScans}</p>
            </div>
            <div className="w-12 h-12 bg-warning-900/30 rounded-lg flex items-center justify-center">
              <Clock className="h-6 w-6 text-warning-400" />
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Quick Actions */}
        <div className="lg:col-span-1">
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white flex items-center">
                <TrendingUp className="h-5 w-5 mr-2 text-primary-400" />
                Quick Actions
              </h2>
            </div>
            <div className="p-6 space-y-4">
              {quickActions.map((action, index) => (
                <Link
                  key={index}
                  to={action.link}
                  className="block p-4 rounded-lg border border-gray-700 hover:border-gray-600 transition-all duration-200 group"
                >
                  <div className="flex items-start space-x-3">
                    <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                      action.color === 'primary' ? 'bg-primary-900/30 group-hover:bg-primary-900/50' :
                      action.color === 'secondary' ? 'bg-gray-700 group-hover:bg-gray-600' :
                      'bg-success-900/30 group-hover:bg-success-900/50'
                    }`}>
                      <action.icon className={`h-5 w-5 ${
                        action.color === 'primary' ? 'text-primary-400' :
                        action.color === 'secondary' ? 'text-gray-400' :
                        'text-success-400'
                      }`} />
                    </div>
                    <div className="flex-1">
                      <h3 className="font-medium text-white group-hover:text-primary-300 transition-colors">
                        {action.title}
                      </h3>
                      <p className="text-sm text-gray-400 mt-1">
                        {action.description}
                      </p>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </div>

        {/* Recent Scans */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white flex items-center">
                <Shield className="h-5 w-5 mr-2 text-primary-400" />
                Recent Scans
              </h2>
            </div>
            <div className="p-6">
              {isLoading ? (
                <div className="flex items-center justify-center py-8">
                  <div className="spinner"></div>
                </div>
              ) : !scans?.data || scans.data.length === 0 ? (
                <div className="text-center py-8">
                  <Shield className="h-12 w-12 text-gray-600 mx-auto mb-4" />
                  <p className="text-gray-400 mb-4">No scans yet</p>
                  <Link to="/new-scan" className="btn-primary">
                    Create Your First Scan
                  </Link>
                </div>
              ) : (
                <div className="space-y-4">
                  {scans.data.map((scan) => (
                    <Link
                      key={scan.id}
                      to={`/scan/${scan.id}`}
                      className="block p-4 rounded-lg border border-gray-700 hover:border-gray-600 transition-all duration-200 group"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          {getStatusIcon(scan.status)}
                          <div>
                            <h3 className="font-medium text-white group-hover:text-primary-300 transition-colors">
                              {scan.target_url}
                            </h3>
                            <p className="text-sm text-gray-400">
                              {format(new Date(scan.created_at), 'MMM dd, yyyy HH:mm')}
                            </p>
                          </div>
                        </div>
                        <div className="flex items-center space-x-3">
                          {scan.total_vulnerabilities > 0 && (
                            <div className="text-right">
                              <p className="text-sm text-gray-300">
                                {scan.total_vulnerabilities} vulnerabilities
                              </p>
                              <div className="flex items-center space-x-2 text-xs flex-wrap gap-1">
                                {scan.critical_vulnerabilities > 0 && (
                                  <span className="badge bg-purple-900/50 text-purple-300 border border-purple-500 text-xs">
                                    {scan.critical_vulnerabilities} Critical
                                  </span>
                                )}
                                {scan.high_vulnerabilities > 0 && (
                                  <span className="badge badge-danger text-xs">
                                    {scan.high_vulnerabilities} High
                                  </span>
                                )}
                                {scan.medium_vulnerabilities > 0 && (
                                  <span className="badge badge-warning text-xs">
                                    {scan.medium_vulnerabilities} Medium
                                  </span>
                                )}
                                {scan.low_vulnerabilities > 0 && (
                                  <span className="badge badge-info text-xs">
                                    {scan.low_vulnerabilities} Low
                                  </span>
                                )}
                              </div>
                            </div>
                          )}
                          <span className={getStatusBadge(scan.status)}>
                            {scan.status}
                          </span>
                        </div>
                      </div>
                    </Link>
                  ))}
                  
                  <div className="pt-4 border-t border-gray-700">
                    <Link to="/history" className="text-primary-400 hover:text-primary-300 text-sm font-medium">
                      View all scans →
                    </Link>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Security Tips */}
      <div className="mt-8">
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Security Tips</h2>
          </div>
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-3">
                <h3 className="font-medium text-white">Best Practices</h3>
                <ul className="space-y-2 text-sm text-gray-300">
                  <li className="flex items-start">
                    <span className="text-primary-400 mr-2">•</span>
                    Always test on systems you own or have explicit permission to test
                  </li>
                  <li className="flex items-start">
                    <span className="text-primary-400 mr-2">•</span>
                    Schedule regular scans to catch new vulnerabilities
                  </li>
                  <li className="flex items-start">
                    <span className="text-primary-400 mr-2">•</span>
                    Review and fix high-severity issues immediately
                  </li>
                </ul>
              </div>
              <div className="space-y-3">
                <h3 className="font-medium text-white">OWASP Top 10 Coverage</h3>
                <ul className="space-y-2 text-sm text-gray-300">
                  <li className="flex items-start">
                    <span className="text-success-400 mr-2">✓</span>
                    SQL Injection
                  </li>
                  <li className="flex items-start">
                    <span className="text-success-400 mr-2">✓</span>
                    Cross-Site Scripting (XSS)
                  </li>
                  <li className="flex items-start">
                    <span className="text-success-400 mr-2">✓</span>
                    Security Misconfigurations
                  </li>
                  <li className="flex items-start">
                    <span className="text-success-400 mr-2">✓</span>
                    And more...
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;