import { ReactNode } from 'react';

interface PageHeaderProps {
  title: string;
  subtitle?: string;
  tenantName?: string;
  actions?: ReactNode;
}

export function PageHeader({ title, subtitle, tenantName, actions }: PageHeaderProps) {
  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between h-16 sm:h-auto py-4 sm:py-0 gap-4">
          <div className="flex items-center">
            <h1 className="text-xl font-bold text-gray-900">{title}</h1>
            {tenantName && (
              <span className="ml-4 px-2 py-1 text-xs font-medium bg-indigo-100 text-indigo-800 rounded-full">
                {tenantName}
              </span>
            )}
          </div>
          {subtitle && (
            <p className="text-gray-500 text-sm">{subtitle}</p>
          )}
          {actions && (
            <div className="flex items-center space-x-4 w-full sm:w-auto justify-end">
              {actions}
            </div>
          )}
        </div>
      </div>
    </header>
  );
}