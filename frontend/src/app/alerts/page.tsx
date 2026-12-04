'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import api from '@/lib/api';
import { TableSkeleton, EmptyState, ErrorState, PageHeader, Navigation } from '@/components';

interface Alert {
  id: string;
  tenant_id: string;
  title: string;
  description: string | null;
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'open' | 'investigating' | 'resolved' | 'false_positive';
  source: string | null;
  source_event_id: string | null;
  raw_data: string | null;
  created_at: string;
  updated_at: string;
}

interface AlertsResponse {
  alerts: Alert[];
  total: number;
  page: number;
  page_size: number;
}

const SEVERITY_COLORS: Record<string, string> = {
  low: 'bg-blue-100 text-blue-800',
  medium: 'bg-yellow-100 text-yellow-800',
  high: 'bg-orange-100 text-orange-800',
  critical: 'bg-red-100 text-red-800',
};

const STATUS_COLORS: Record<string, string> = {
  open: 'bg-gray-100 text-gray-800',
  investigating: 'bg-blue-100 text-blue-800',
  resolved: 'bg-green-100 text-green-800',
  false_positive: 'bg-purple-100 text-purple-800',
};

export default function AlertsPage() {
  const { user, isLoading: authLoading, logout } = useAuth();
  const router = useRouter();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [severityFilter, setSeverityFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const fetchAlerts = async () => {
    try {
      setIsLoading(true);
      const params = new URLSearchParams();
      params.append('page', page.toString());
      params.append('page_size', pageSize.toString());
      if (severityFilter) params.append('severity', severityFilter);
      if (statusFilter) params.append('status', statusFilter);

      const response = await api.get<AlertsResponse>('/alerts?' + params.toString());
      setAlerts(response.data.alerts);
      setTotal(response.data.total);
      setError('');
    } catch (err: unknown) {
      const axiosError = err as { response?: { status?: number; data?: { detail?: string } } };
      if (axiosError.response?.status === 401) {
        router.push('/login');
      } else {
        setError(axiosError.response?.data?.detail || 'Failed to fetch alerts');
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [page, severityFilter, statusFilter]);

  if (authLoading || isLoading) {
    return <TableSkeleton rows={5} columns={6} />;
  }

  if (!user) {
    return null;
  }

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString();
  };

  const getSeverityBadge = (severity: string) => {
    const colorClass = SEVERITY_COLORS[severity] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-2 py-1 text-xs font-medium rounded-full ' + colorClass}>
        {severity}
      </span>
    );
  };

  const getStatusBadge = (status: string) => {
    const colorClass = STATUS_COLORS[status] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-2 py-1 text-xs font-medium rounded-full ' + colorClass}>
        {status.replace('_', ' ')}
      </span>
    );
  };

  const handleRetry = () => {
    fetchAlerts();
  };

  if (error) {
    return (
      <ErrorState
        message={error}
        onRetry={handleRetry}
        onGoBack={() => router.push('/')}
      />
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <PageHeader
        title="Alerts"
        subtitle={total + ' total alerts'}
        tenantName={user.tenant_name}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Filters - responsive */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 mb-6">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="w-full sm:w-48">
              <label className="block text-sm font-medium text-gray-700 mb-1">Severity</label>
              <select value={severityFilter} onChange={(e) => { setSeverityFilter(e.target.value); setPage(1); }} className="block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md">
                <option value="">All Severities</option>
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="critical">Critical</option>
              </select>
            </div>
            <div className="w-full sm:w-48">
              <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
              <select value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }} className="block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md">
                <option value="">All Statuses</option>
                <option value="open">Open</option>
                <option value="investigating">Investigating</option>
                <option value="resolved">Resolved</option>
                <option value="false_positive">False Positive</option>
              </select>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50 hidden md:table-header-group">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Title</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Severity</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden sm:table-cell">Source</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider hidden md:table-cell">Created</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {alerts.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-6 py-12">
                      <EmptyState
                        title="No alerts found"
                        description="There are no alerts matching your current filters. Try adjusting your search criteria or check back later."
                        icon={
                          <svg className="h-12 w-12" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                          </svg>
                        }
                      />
                    </td>
                  </tr>
                ) : (
                  alerts.map((alert) => (
                    <tr key={alert.id} className="hover:bg-gray-50 cursor-pointer" onClick={() => router.push('/alerts/' + alert.id)}>
                      <td className="px-4 sm:px-6 py-4">
                        <div className="text-sm font-medium text-gray-900">{alert.title}</div>
                        {alert.description && <div className="text-sm text-gray-500 truncate max-w-xs hidden sm:block">{alert.description}</div>}
                      </td>
                      <td className="px-4 sm:px-6 py-4">{getSeverityBadge(alert.severity)}</td>
                      <td className="px-4 sm:px-6 py-4">{getStatusBadge(alert.status)}</td>
                      <td className="px-4 sm:px-6 py-4 hidden sm:table-cell text-sm text-gray-500">{alert.source || '-'}</td>
                      <td className="px-4 sm:px-6 py-4 hidden md:table-cell text-sm text-gray-500">{formatDate(alert.created_at)}</td>
                      <td className="px-4 sm:px-6 py-4">
                        <button onClick={(e) => { e.stopPropagation(); router.push('/alerts/' + alert.id); }} className="text-indigo-600 hover:text-indigo-900 text-sm font-medium">
                          View
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {/* Mobile card view */}
          <div className="md:hidden divide-y divide-gray-200">
            {alerts.map((alert) => (
              <div key={alert.id} className="p-4 hover:bg-gray-50 cursor-pointer" onClick={() => router.push('/alerts/' + alert.id)}>
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900 truncate">{alert.title}</h3>
                    {alert.description && <p className="text-sm text-gray-500 truncate mt-1">{alert.description}</p>}
                    <div className="flex flex-wrap items-center gap-2 mt-2">
                      {getSeverityBadge(alert.severity)}
                      {getStatusBadge(alert.status)}
                      <span className="text-xs text-gray-500 hidden sm:inline">{alert.source || 'Unknown'}</span>
                      <span className="text-xs text-gray-500">{formatDate(alert.created_at)}</span>
                    </div>
                  </div>
                  <button onClick={(e) => { e.stopPropagation(); router.push('/alerts/' + alert.id); }} className="text-indigo-600 hover:text-indigo-900 text-sm font-medium ml-4">
                    View
                  </button>
                </div>
              </div>
            ))}
          </div>

          {total > pageSize && (
            <div className="px-4 sm:px-6 py-4 border-t border-gray-200 flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="text-sm text-gray-500">
                Showing {((page - 1) * pageSize) + 1} to {Math.min(page * pageSize, total)} of {total}
              </div>
              <div className="flex space-x-2">
                <button onClick={() => setPage(page - 1)} disabled={page === 1} className="px-3 py-1 text-sm border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed">Previous</button>
                <button onClick={() => setPage(page + 1)} disabled={page * pageSize >= total} className="px-3 py-1 text-sm border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed">Next</button>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}