'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import api from '@/lib/api';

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

function formatJson(raw: string | null) {
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw);
    return JSON.stringify(parsed, null, 2);
  } catch {
    return raw;
  }
}

export default function AlertDetailPage() {
  const params = useParams();
  const { user, isLoading: authLoading, logout } = useAuth();
  const router = useRouter();
  const [alert, setAlert] = useState<Alert | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAlert = async () => {
      try {
        setIsLoading(true);
        const response = await api.get<Alert>('/alerts/' + params.id);
        setAlert(response.data);
      } catch (err: unknown) {
        const axiosError = err as { response?: { status?: number; data?: { detail?: string } } };
        if (axiosError.response?.status === 401) {
          router.push('/login');
        } else if (axiosError.response?.status === 404) {
          setError('Alert not found');
        } else {
          setError(axiosError.response?.data?.detail || 'Failed to fetch alert');
        }
      } finally {
        setIsLoading(false);
      }
    };

    fetchAlert();
  }, [params.id]);

  if (authLoading || isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-indigo-500 border-t-transparent"></div>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="max-w-md mx-auto p-6 bg-white rounded-lg shadow-sm border border-gray-200 text-center">
          <h2 className="text-xl font-bold text-gray-900 mb-2">Error</h2>
          <p className="text-gray-500 mb-6">{error}</p>
          <button onClick={() => router.push('/alerts')} className="text-indigo-600 hover:text-indigo-900">
            Back to alerts
          </button>
        </div>
      </div>
    );
  }

  if (!alert) {
    return null;
  }

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString();
  };

  const getSeverityBadge = (severity: string) => {
    const colorClass = SEVERITY_COLORS[severity] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-3 py-1 text-sm font-medium rounded-full ' + colorClass}>
        {severity}
      </span>
    );
  };

  const getStatusBadge = (status: string) => {
    const colorClass = STATUS_COLORS[status] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-3 py-1 text-sm font-medium rounded-full ' + colorClass}>
        {status.replace('_', ' ')}
      </span>
    );
  };

  const formattedRawData = formatJson(alert.raw_data);

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <button onClick={() => router.push('/alerts')} className="text-gray-500 hover:text-gray-700 mr-4">
                <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
              </button>
              <div>
                <h1 className="text-xl font-bold text-gray-900">SentinelDesk</h1>
                <span className="ml-2 px-2 py-1 text-xs font-medium bg-indigo-100 text-indigo-800 rounded-full">
                  {user.tenant_name}
                </span>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-500">{user.full_name} ({user.role})</span>
              <button onClick={() => { logout(); router.push('/login'); }} className="text-sm text-gray-500 hover:text-gray-700">
                Sign out
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">{alert.title}</h2>
            <div className="flex items-center space-x-3 mt-2">
              {getSeverityBadge(alert.severity)}
              {getStatusBadge(alert.status)}
              <span className="text-sm text-gray-500">Created: {formatDate(alert.created_at)}</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-3">Description</h3>
              <p className="text-gray-600 whitespace-pre-wrap">{alert.description || 'No description provided'}</p>
            </div>

            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-3">Source Information</h3>
              <dl className="grid grid-cols-2 gap-4">
                <div>
                  <dt className="text-sm text-gray-500">Source</dt>
                  <dd className="text-sm font-medium text-gray-900">{alert.source || 'Unknown'}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Source Event ID</dt>
                  <dd className="text-sm font-medium text-gray-900 font-mono">{alert.source_event_id || 'N/A'}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Created</dt>
                  <dd className="text-sm font-medium text-gray-900">{formatDate(alert.created_at)}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Updated</dt>
                  <dd className="text-sm font-medium text-gray-900">{formatDate(alert.updated_at)}</dd>
                </div>
              </dl>
            </div>

            {formattedRawData && (
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-3">Raw Event Data</h3>
                <pre className="bg-gray-100 p-4 rounded-md text-sm text-gray-700 overflow-x-auto max-h-96 font-mono">
                  {formattedRawData}
                </pre>
              </div>
            )}
          </div>

          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <button
                  onClick={() => router.push('/alerts')}
                  className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-md"
                >
                  Back to list
                </button>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Alert ID</h3>
              <code className="text-sm font-mono text-gray-600 break-all">{alert.id}</code>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}