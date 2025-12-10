import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { scansAPI } from '../services/api';
import { 
  Search, 
  Filter, 
  Clock, 
  CheckCircle, 
  XCircle, 
  Zap,
  Calendar,
  ExternalLink
} from 'lucide-react';
import { format } from 'date-fns';

const ScanHistory = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');

  const { data: scans, isLoading } = useQuery(
    ['all-scans', searchTerm, statusFilter, sortBy, sortOrder],
    () => scansAPI.getScans({
      search: searchTerm,
      status: statusFilter,
      sort_by: sortBy,
      sort_order: sortOrder,
      limit: 50
    })
  );

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-success-400" />;
      case 'running':
        return <Zap className="h-5 w-5 text-primary-400 animate-pulse" />;
      case 'failed':
        return <XCircle className="h-5 w-5 text-danger-400" />;
      case 'cancelled':
        return <XCircle className="h-5 w-5 text-gray-400" />;
      default:
        return <Clock className="h-5 w-5 text-warning-400" />;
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
      case 'cancelled':
        return `${baseClasses} status-cancelled`;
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

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          Scan History
        </h1>
        <p className="text-gray-400">
          View and manage your vulnerability scan history
        </p>
      </div>

      {/* Filters */}
      <div className="card mb-6">
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Search */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Search
              </label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  className="input pl-10"
                  placeholder="Search by URL..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>
            </div>

            {/* Status Filter */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Status
              </label>
              <select
                className="input"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <option value="">All Statuses</option>
                <option value="pending">Pending</option>
                <option value="running">Running</option>
                <option value="completed">Completed</option>
                <option value="failed">Failed</option>
                <option value="cancelled">Cancelled</option>
              </select>
            </div>

            {/* Sort By */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Sort By
              </label>
              <select
                className="input"
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
              >
                <option value="created_at">Date Created</option>
                <option value="status">Status</option>
                <option value="total_vulnerabilities">Vulnerabilities</option>
                <option value="scan_duration">Duration</option>
              </select>
            </div>

            {/* Sort Order */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Order
              </label>
              <select
                className="input"
                value={sortOrder}
                onChange={(e) => setSortOrder(e.target.value)}
              >
                <option value="desc">Newest First</option>
                <option value="asc">Oldest First</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Scans List */}
      <div className="card">
        <div className="card-header">
          <h2 className="text-lg font-semibold text-white flex items-center">
            <Calendar className="h-5 w-5 mr-2 text-primary-400" />
            Scans ({scans?.data?.length || 0})
          </h2>
        </div>
        <div className="p-6">
          {isLoading ? (
            <div className="flex items-center justify-center py-12">
              <div className="spinner"></div>
            </div>
          ) : !scans?.data || scans.data.length === 0 ? (
            <div className="text-center py-12">
              <Clock className="h-12 w-12 text-gray-600 mx-auto mb-4" />
              <p className="text-gray-400 mb-4">No scans found</p>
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
                    <div className="flex items-center space-x-4">
                      {getStatusIcon(scan.status)}
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <h3 className="font-medium text-white group-hover:text-primary-300 transition-colors">
                            {scan.target_url}
                          </h3>
                          <span className={getStatusBadge(scan.status)}>
                            {scan.status}
                          </span>
                        </div>
                        
                        <div className="flex items-center space-x-6 text-sm text-gray-400">
                          <span>
                            {format(new Date(scan.created_at), 'MMM dd, yyyy HH:mm')}
                          </span>
                          <span>
                            Duration: {formatDuration(scan.scan_duration)}
                          </span>
                          {scan.total_vulnerabilities > 0 && (
                            <span>
                              {scan.total_vulnerabilities} vulnerabilities found
                            </span>
                          )}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center space-x-4">
                      {scan.total_vulnerabilities > 0 && (
                        <div className="text-right">
                          <div className="flex items-center space-x-2 text-xs">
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
                      
                      {scan.status === 'completed' && (
                        <ExternalLink className="h-4 w-4 text-gray-400 group-hover:text-primary-400 transition-colors" />
                      )}
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ScanHistory;