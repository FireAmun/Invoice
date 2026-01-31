import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { PaginatedResponse } from '@/lib/api'
import { formatCurrency, formatDate, getStatusBadgeClass, getStatusText, getDueDays } from '@/lib/utils'
import type { InvoiceListItem } from '@/types'
import { Plus, Search, ChevronLeft, ChevronRight, FileText } from 'lucide-react'

const statusOptions = [
  { value: '', label: 'All Status' },
  { value: 'draft', label: 'Draft' },
  { value: 'sent', label: 'Sent' },
  { value: 'paid', label: 'Paid' },
  { value: 'overdue', label: 'Overdue' },
  { value: 'cancelled', label: 'Cancelled' },
]

export default function InvoicesPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [searchTerm, setSearchTerm] = useState(searchParams.get('search') || '')
  
  const page = parseInt(searchParams.get('page') || '1', 10)
  const status = searchParams.get('status') || ''
  const search = searchParams.get('search') || ''
  
  const { data, isLoading } = useQuery({
    queryKey: ['invoices', page, status, search],
    queryFn: async () => {
      const params: Record<string, any> = { page, page_size: 20 }
      if (status) params.status = status
      if (search) params.search = search
      
      const res = await api.get<PaginatedResponse<InvoiceListItem>>('/invoices', { params })
      return res.data
    },
  })
  
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    const params = new URLSearchParams(searchParams)
    if (searchTerm) {
      params.set('search', searchTerm)
    } else {
      params.delete('search')
    }
    params.set('page', '1')
    setSearchParams(params)
  }
  
  const handleStatusChange = (value: string) => {
    const params = new URLSearchParams(searchParams)
    if (value) {
      params.set('status', value)
    } else {
      params.delete('status')
    }
    params.set('page', '1')
    setSearchParams(params)
  }
  
  const handlePageChange = (newPage: number) => {
    const params = new URLSearchParams(searchParams)
    params.set('page', newPage.toString())
    setSearchParams(params)
  }
  
  return (
    <div className="space-y-6">
      {/* Page header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Invoices</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your invoices and track payments
          </p>
        </div>
        <Link to="/invoices/new" className="btn-primary">
          <Plus className="w-4 h-4" />
          New Invoice
        </Link>
      </div>
      
      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <form onSubmit={handleSearch} className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search invoices..."
                className="input pl-10"
              />
            </div>
          </form>
          
          <div className="flex gap-2">
            <select
              value={status}
              onChange={(e) => handleStatusChange(e.target.value)}
              className="input w-40"
            >
              {statusOptions.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>
      
      {/* Invoice list */}
      <div className="card">
        {isLoading ? (
          <div className="p-8 text-center text-gray-500">Loading...</div>
        ) : data?.items.length === 0 ? (
          <div className="p-8 text-center">
            <FileText className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No invoices found</h3>
            <p className="mt-1 text-sm text-gray-500">
              {search || status
                ? 'Try adjusting your filters.'
                : 'Get started by creating your first invoice.'}
            </p>
            {!search && !status && (
              <div className="mt-4">
                <Link to="/invoices/new" className="btn-primary">
                  <Plus className="w-4 h-4" />
                  Create Invoice
                </Link>
              </div>
            )}
          </div>
        ) : (
          <>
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
                      Date
                    </th>
                    <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Due Date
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
                  {data?.items.map((invoice) => {
                    const dueDays = getDueDays(invoice.due_date)
                    
                    return (
                      <tr key={invoice.id} className="hover:bg-gray-50">
                        <td className="px-5 py-4 whitespace-nowrap">
                          <Link
                            to={`/invoices/${invoice.id}`}
                            className="text-sm font-medium text-primary-600 hover:text-primary-500"
                          >
                            {invoice.invoice_number}
                          </Link>
                        </td>
                        <td className="px-5 py-4 whitespace-nowrap">
                          <p className="text-sm text-gray-900">{invoice.client_name || '—'}</p>
                        </td>
                        <td className="px-5 py-4 whitespace-nowrap">
                          <p className="text-sm text-gray-500">{formatDate(invoice.issue_date)}</p>
                        </td>
                        <td className="px-5 py-4 whitespace-nowrap">
                          <p className="text-sm text-gray-500">{formatDate(invoice.due_date)}</p>
                          {invoice.status === 'overdue' && (
                            <p className="text-xs text-error-600">{dueDays.days} days overdue</p>
                          )}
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
                          {invoice.paid_amount > 0 && invoice.paid_amount < invoice.total && (
                            <p className="text-xs text-gray-500">
                              Paid: {formatCurrency(invoice.paid_amount, invoice.currency)}
                            </p>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
            
            {/* Pagination */}
            {data && data.pages > 1 && (
              <div className="px-5 py-4 border-t border-gray-200 flex items-center justify-between">
                <p className="text-sm text-gray-500">
                  Showing {(page - 1) * 20 + 1} to {Math.min(page * 20, data.total)} of {data.total} invoices
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={() => handlePageChange(page - 1)}
                    disabled={page === 1}
                    className="btn-secondary"
                  >
                    <ChevronLeft className="w-4 h-4" />
                    Prev
                  </button>
                  <button
                    onClick={() => handlePageChange(page + 1)}
                    disabled={page === data.pages}
                    className="btn-secondary"
                  >
                    Next
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
