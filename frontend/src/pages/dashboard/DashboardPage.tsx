import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { PaginatedResponse } from '@/lib/api'
import { formatCurrency, getStatusBadgeClass, getStatusText } from '@/lib/utils'
import type { InvoiceListItem } from '@/types'
import { FileText, Plus, TrendingUp, AlertCircle, Users, DollarSign, CheckCircle } from 'lucide-react'

interface DashboardStats {
  total_invoices: number
  total_clients: number
  total_revenue: number
  pending_amount: number
  paid_amount: number
  overdue_amount: number
  draft_count: number
  sent_count: number
  paid_count: number
  overdue_count: number
  currency: string
}

export default function DashboardPage() {
  // Fetch dashboard stats
  const { data: stats } = useQuery({
    queryKey: ['dashboard', 'stats'],
    queryFn: async () => {
      const res = await api.get<DashboardStats>('/dashboard/stats')
      return res.data
    },
  })
  
  // Fetch recent invoices
  const { data: invoicesData, isLoading } = useQuery({
    queryKey: ['invoices', 'recent'],
    queryFn: async () => {
      const res = await api.get<PaginatedResponse<InvoiceListItem>>('/invoices', {
        params: { page: 1, page_size: 5 },
      })
      return res.data
    },
  })
  
  return (
    <div className="space-y-6">
      {/* Page header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Dashboard</h1>
          <p className="mt-1 text-sm text-gray-500">
            Overview of your invoicing activity
          </p>
        </div>
        <Link to="/invoices/new" className="btn-primary">
          <Plus className="w-4 h-4" />
          New Invoice
        </Link>
      </div>
      
      {/* Stats cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div className="card p-5">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <FileText className="w-8 h-8 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Invoices</p>
              <p className="text-2xl font-semibold text-gray-900">{stats?.total_invoices || 0}</p>
            </div>
          </div>
        </div>
        
        <div className="card p-5">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Users className="w-8 h-8 text-blue-500" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Clients</p>
              <p className="text-2xl font-semibold text-gray-900">{stats?.total_clients || 0}</p>
            </div>
          </div>
        </div>
        
        <div className="card p-5">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <TrendingUp className="w-8 h-8 text-warning-500" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Pending Amount</p>
              <p className="text-2xl font-semibold text-gray-900">
                {formatCurrency(stats?.pending_amount || 0)}
              </p>
            </div>
          </div>
        </div>
        
        <div className="card p-5">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <AlertCircle className="w-8 h-8 text-error-500" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Overdue</p>
              <p className="text-2xl font-semibold text-gray-900">{stats?.overdue_count || 0}</p>
            </div>
          </div>
        </div>
      </div>
      
      {/* Revenue summary */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <div className="card p-5 bg-gradient-to-br from-success-50 to-success-100 border-success-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-success-700">Total Revenue</p>
              <p className="text-2xl font-bold text-success-900 mt-1">
                {formatCurrency(stats?.total_revenue || 0)}
              </p>
            </div>
            <CheckCircle className="w-10 h-10 text-success-500" />
          </div>
        </div>
        
        <div className="card p-5 bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-blue-700">Paid Amount</p>
              <p className="text-2xl font-bold text-blue-900 mt-1">
                {formatCurrency(stats?.paid_amount || 0)}
              </p>
            </div>
            <DollarSign className="w-10 h-10 text-blue-500" />
          </div>
        </div>
        
        <div className="card p-5 bg-gradient-to-br from-error-50 to-error-100 border-error-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-error-700">Overdue Amount</p>
              <p className="text-2xl font-bold text-error-900 mt-1">
                {formatCurrency(stats?.overdue_amount || 0)}
              </p>
            </div>
            <AlertCircle className="w-10 h-10 text-error-500" />
          </div>
        </div>
      </div>
      
      {/* Recent invoices */}
      <div className="card">
        <div className="px-5 py-4 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-medium text-gray-900">Recent Invoices</h2>
            <Link to="/invoices" className="text-sm font-medium text-primary-600 hover:text-primary-500">
              View all →
            </Link>
          </div>
        </div>
        
        {isLoading ? (
          <div className="p-8 text-center text-gray-500">Loading...</div>
        ) : invoicesData?.items.length === 0 ? (
          <div className="p-8 text-center">
            <FileText className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No invoices yet</h3>
            <p className="mt-1 text-sm text-gray-500">
              Get started by creating your first invoice.
            </p>
            <div className="mt-4">
              <Link to="/invoices/new" className="btn-primary">
                <Plus className="w-4 h-4" />
                Create Invoice
              </Link>
            </div>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Invoice
                  </th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Client
                  </th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-5 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Amount
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {invoicesData?.items.map((invoice) => (
                  <tr key={invoice.id} className="hover:bg-gray-50">
                    <td className="px-5 py-4 whitespace-nowrap">
                      <Link
                        to={`/invoices/${invoice.id}`}
                        className="text-sm font-medium text-primary-600 hover:text-primary-500"
                      >
                        {invoice.invoice_number}
                      </Link>
                      <p className="text-xs text-gray-500">{invoice.issue_date}</p>
                    </td>
                    <td className="px-5 py-4 whitespace-nowrap">
                      <p className="text-sm text-gray-900">{invoice.client_name || '—'}</p>
                    </td>
                    <td className="px-5 py-4 whitespace-nowrap">
                      <span className={getStatusBadgeClass(invoice.status)}>
                        {getStatusText(invoice.status)}
                      </span>
                    </td>
                    <td className="px-5 py-4 whitespace-nowrap text-right">
                      <p className="text-sm font-medium text-gray-900 tabular-nums">
                        {formatCurrency(invoice.total, invoice.currency)}
                      </p>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
