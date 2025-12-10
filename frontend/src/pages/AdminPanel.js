import React from 'react';
import { useQuery } from 'react-query';
import { adminAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { 
  Users, 
  BarChart3, 
  Shield, 
  AlertTriangle,
  TrendingUp,
  Activity,
  Database,
  Globe
} from 'lucide-react';

const AdminPanel = () => {
  const { user } = useAuth();

  const { data: stats, isLoading } = useQuery('admin-stats', adminAPI.getStats);

  if (isLoading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex items-center justify-center h-64">
          <div className="spinner"></div>
        </div>
      </div>
    );
  }

  const statsData = stats?.data || {};

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          Admin Dashboard
        </h1>
        <p className="text-gray-400">
          System overview and user management
        </p>
      </div>

      {/* System Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Total Users</p>
              <p className="text-2xl font-bold text-white">{statsData.total_users || 0}</p>
            </div>
            <div className="w-12 h-12 bg-primary-900/30 rounded-lg flex items-center justify-center">
              <Users className="h-6 w-6 text-primary-400" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Total Scans</p>
              <p className="text-2xl font-bold text-white">{statsData.total_scans || 0}</p>
            </div>
            <div className="w-12 h-12 bg-success-900/30 rounded-lg flex items-center justify-center">
              <Shield className="h-6 w-6 text-success-400" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">Vulnerabilities Found</p>
              <p className="text-2xl font-bold text-white">{statsData.total_vulnerabilities || 0}</p>
            </div>
            <div className="w-12 h-12 bg-danger-900/30 rounded-lg flex items-center justify-center">
              <AlertTriangle className="h-6 w-6 text-danger-400" />
            </div>
          </div>
        </div>

        <div className="card p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-400 mb-1">System Health</p>
              <p className="text-2xl font-bold text-success-400">Healthy</p>
            </div>
            <div className="w-12 h-12 bg-success-900/30 rounded-lg flex items-center justify-center">
              <Activity className="h-6 w-6 text-success-400" />
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Recent Activity */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <Activity className="h-5 w-5 mr-2 text-primary-400" />
              Recent Scans
            </h2>
          </div>
          <div className="p-6">
            {statsData.recent_scans && statsData.recent_scans.length > 0 ? (
              <div className="space-y-4">
                {statsData.recent_scans.slice(0, 5).map((scan) => (
                  <div key={scan.id} className="flex items-center space-x-3 p-3 rounded-lg border border-gray-700">
                    <div className="w-2 h-2 bg-primary-400 rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm text-white font-medium">
                        {scan.target_url}
                      </p>
                      <p className="text-xs text-gray-400">
                        {scan.status} - {scan.total_vulnerabilities} vulnerabilities
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-4">No recent scans</p>
            )}
          </div>
        </div>

        {/* Vulnerability Distribution */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <BarChart3 className="h-5 w-5 mr-2 text-primary-400" />
              Vulnerability Types
            </h2>
          </div>
          <div className="p-6">
            {statsData.vulnerability_distribution && Object.keys(statsData.vulnerability_distribution).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(statsData.vulnerability_distribution).map(([type, count]) => (
                  <div key={type} className="flex items-center justify-between">
                    <span className="text-sm text-gray-300 capitalize">
                      {type.replace('_', ' ')}
                    </span>
                    <span className="badge badge-info text-sm">{count}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-4">No vulnerability data</p>
            )}
          </div>
        </div>
      </div>

      {/* Admin Actions */}
      <div className="mt-8">
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white flex items-center">
              <TrendingUp className="h-5 w-5 mr-2 text-primary-400" />
              Admin Actions
            </h2>
          </div>
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <button className="btn-primary flex items-center justify-center space-x-2">
                <Database className="h-4 w-4" />
                <span>Backup Database</span>
              </button>
              
              <button className="btn-secondary flex items-center justify-center space-x-2">
                <Globe className="h-4 w-4" />
                <span>View Logs</span>
              </button>
              
              <button className="btn-danger flex items-center justify-center space-x-2">
                <AlertTriangle className="h-4 w-4" />
                <span>System Health Check</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminPanel;