'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import api from '@/lib/api';

interface Case {
  id: string;
  tenant_id: string;
  alert_id: string | null;
  assignee_id: string | null;
  title: string;
  description: string | null;
  status: 'open' | 'in_progress' | 'awaiting_info' | 'resolved' | 'closed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
}

interface User {
  id: string;
  email: string;
  full_name: string | null;
  role: string;
}

const STATUS_COLORS: Record<string, string> = {
  open: 'bg-gray-100 text-gray-800',
  in_progress: 'bg-blue-100 text-blue-800',
  awaiting_info: 'bg-yellow-100 text-yellow-800',
  resolved: 'bg-green-100 text-green-800',
  closed: 'bg-purple-100 text-purple-800',
};

const PRIORITY_COLORS: Record<string, string> = {
  low: 'bg-blue-100 text-blue-800',
  medium: 'bg-yellow-100 text-yellow-800',
  high: 'bg-orange-100 text-orange-800',
  critical: 'bg-red-100 text-red-800',
};

export default function CaseDetailPage() {
  const params = useParams();
  const { user, isLoading: authLoading, logout } = useAuth();
  const router = useRouter();
  const [caseData, setCaseData] = useState<Case | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [assignees, setAssignees] = useState<User[]>([]);
  const [newStatus, setNewStatus] = useState('');
  const [newAssignee, setNewAssignee] = useState('');
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    const fetchCase = async () => {
      try {
        setIsLoading(true);
        const response = await api.get<Case>('/cases/' + params.id);
        setCaseData(response.data);
      } catch (err: unknown) {
        const axiosError = err as { response?: { status?: number; data?: { detail?: string } } };
        if (axiosError.response?.status === 401) {
          router.push('/login');
        } else if (axiosError.response?.status === 404) {
          setError('Case not found');
        } else {
          setError(axiosError.response?.data?.detail || 'Failed to fetch case');
        }
      } finally {
        setIsLoading(false);
      }
    };

    const fetchAssignees = async () => {
      try {
        const response = await api.get<User[]>('/users');
        setAssignees(response.data);
      } catch {
        // Ignore error
      }
    };

    fetchCase();
    fetchAssignees();
  }, [params.id]);

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return 'N/A';
    return new Date(dateStr).toLocaleString();
  };

  const getStatusBadge = (status: string) => {
    const colorClass = STATUS_COLORS[status] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-3 py-1 text-sm font-medium rounded-full ' + colorClass}>
        {status.replace('_', ' ')}
      </span>
    );
  };

  const getPriorityBadge = (priority: string) => {
    const colorClass = PRIORITY_COLORS[priority] || 'bg-gray-100 text-gray-800';
    return (
      <span className={'px-3 py-1 text-sm font-medium rounded-full ' + colorClass}>
        {priority}
      </span>
    );
  };

  const handleUpdate = async (field: 'status' | 'assignee_id', value: string) => {
    if (!caseData) return;
    try {
      setUpdating(true);
      await api.patch('/cases/' + caseData.id, { [field]: value });
      setCaseData({ ...caseData, [field]: value });
      if (field === 'status' && value === 'resolved') {
        setCaseData({ ...caseData, resolved_at: new Date().toISOString() });
      }
    } catch (err: unknown) {
      const axiosError = err as { response?: { data?: { detail?: string } } };
      setError(axiosError.response?.data?.detail || 'Failed to update');
    } finally {
      setUpdating(false);
    }
  };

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
          <button onClick={() => router.push('/cases')} className="text-indigo-600 hover:text-indigo-900">
            Back to cases
          </button>
        </div>
      </div>
    );
  }

  if (!caseData) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <button onClick={() => router.push('/cases')} className="text-gray-500 hover:text-gray-700 mr-4">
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
            <h2 className="text-2xl font-bold text-gray-900">{caseData.title}</h2>
            <div className="flex items-center space-x-3 mt-2">
              {getStatusBadge(caseData.status)}
              {getPriorityBadge(caseData.priority)}
              <span className="text-sm text-gray-500">Created: {formatDate(caseData.created_at)}</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-3">Description</h3>
              <p className="text-gray-600 whitespace-pre-wrap">{caseData.description || 'No description provided'}</p>
            </div>

            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Update Case</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                  <select
                    value={newStatus || caseData.status}
                    onChange={(e) => setNewStatus(e.target.value)}
                    className="block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md"
                  >
                    <option value="open">Open</option>
                    <option value="in_progress">In Progress</option>
                    <option value="awaiting_info">Awaiting Info</option>
                    <option value="resolved">Resolved</option>
                    <option value="closed">Closed</option>
                  </select>
                  <button
                    onClick={() => handleUpdate('status', newStatus)}
                    disabled={updating || !newStatus || newStatus === caseData.status}
                    className="mt-2 w-full py-2 px-4 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {updating ? 'Updating...' : 'Update Status'}
                  </button>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Assignee</label>
                  <select
                    value={newAssignee || caseData.assignee_id || ''}
                    onChange={(e) => setNewAssignee(e.target.value)}
                    className="block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md"
                  >
                    <option value="">Unassigned</option>
                    {assignees.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.full_name || u.email}
                      </option>
                    ))}
                  </select>
                  <button
                    onClick={() => handleUpdate('assignee_id', newAssignee)}
                    disabled={updating || newAssignee === (caseData.assignee_id || '')}
                    className="mt-2 w-full py-2 px-4 text-sm font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {updating ? 'Updating...' : 'Update Assignee'}
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Case Information</h3>
              <dl className="space-y-4">
                <div>
                  <dt className="text-sm text-gray-500">Case ID</dt>
                  <dd className="text-sm font-mono text-gray-600 break-all">{caseData.id}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Alert ID</dt>
                  <dd className="text-sm font-mono text-gray-600 break-all">{caseData.alert_id || 'Not linked'}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Current Assignee</dt>
                  <dd className="text-sm font-medium text-gray-900">
                    {caseData.assignee_id ? 'Assigned' : 'Unassigned'}
                  </dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Created</dt>
                  <dd className="text-sm font-medium text-gray-900">{formatDate(caseData.created_at)}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Updated</dt>
                  <dd className="text-sm font-medium text-gray-900">{formatDate(caseData.updated_at)}</dd>
                </div>
                <div>
                  <dt className="text-sm text-gray-500">Resolved</dt>
                  <dd className="text-sm font-medium text-gray-900">{formatDate(caseData.resolved_at)}</dd>
                </div>
              </dl>
            </div>

            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h3>
              <div className="space-y-2">
                <button
                  onClick={() => router.push('/cases')}
                  className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 rounded-md"
                >
                  Back to list
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}