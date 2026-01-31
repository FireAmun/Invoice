import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import api from '@/lib/api'
import { formatCurrency, formatDate, getStatusBadgeClass, getStatusText } from '@/lib/utils'
import type { Invoice } from '@/types'
import { ArrowLeft, Download, Trash2, Send, CheckCircle, Edit, Loader2 } from 'lucide-react'

export default function InvoiceDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [downloadingPdf, setDownloadingPdf] = useState(false)
  
  const { data: invoice, isLoading, error } = useQuery({
    queryKey: ['invoice', id],
    queryFn: async () => {
      const res = await api.get<Invoice>(`/invoices/${id}`)
      return res.data
    },
  })
  
  const updateStatusMutation = useMutation({
    mutationFn: async (status: string) => {
      const res = await api.post<Invoice>(`/invoices/${id}/status`, { status })
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['invoice', id] })
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
    },
  })
  
  const deleteMutation = useMutation({
    mutationFn: async () => {
      await api.delete(`/invoices/${id}`)
    },
    onSuccess: () => {
      navigate('/invoices')
    },
  })
  
  const handleDownloadPdf = async () => {
    setDownloadingPdf(true)
    try {
      const res = await api.get(`/invoices/${id}/pdf`, {
        responseType: 'blob',
      })
      const blob = new Blob([res.data], { type: 'application/pdf' })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `invoice-${invoice?.invoice_number || id}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Failed to download PDF:', err)
      alert('Failed to download PDF. Please try again.')
    } finally {
      setDownloadingPdf(false)
    }
  }
  
  const handleMarkAsSent = () => {
    if (confirm('Mark this invoice as sent?')) {
      updateStatusMutation.mutate('sent')
    }
  }
  
  const handleMarkAsPaid = () => {
    if (confirm('Mark this invoice as paid?')) {
      updateStatusMutation.mutate('paid')
    }
  }
  
  const handleDelete = () => {
    if (confirm('Are you sure you want to delete this invoice? This action cannot be undone.')) {
      deleteMutation.mutate()
    }
  }
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <p className="text-gray-500">Loading invoice...</p>
      </div>
    )
  }
  
  if (error || !invoice) {
    return (
      <div className="flex flex-col items-center justify-center h-64">
        <p className="text-gray-500 mb-4">Invoice not found</p>
        <Link to="/invoices" className="btn-secondary">
          Back to Invoices
        </Link>
      </div>
    )
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/invoices')}
            className="p-2 -ml-2 text-gray-400 hover:text-gray-500"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-semibold text-gray-900">
                {invoice.invoice_number}
              </h1>
              <span className={getStatusBadgeClass(invoice.status)}>
                {getStatusText(invoice.status)}
              </span>
            </div>
            <p className="mt-1 text-sm text-gray-500">
              Created on {formatDate(invoice.created_at)}
            </p>
          </div>
        </div>
        
        <div className="flex gap-2">
          {invoice.status === 'draft' && (
            <>
              <Link to={`/invoices/${id}/edit`} className="btn-secondary">
                <Edit className="w-4 h-4" />
                Edit
              </Link>
              <button onClick={handleMarkAsSent} className="btn-primary">
                <Send className="w-4 h-4" />
                Mark as Sent
              </button>
            </>
          )}
          {['sent', 'viewed', 'overdue'].includes(invoice.status) && (
            <button onClick={handleMarkAsPaid} className="btn-primary">
              <CheckCircle className="w-4 h-4" />
              Mark as Paid
            </button>
          )}
          <button
            onClick={handleDownloadPdf}
            disabled={downloadingPdf}
            className="btn-secondary"
          >
            {downloadingPdf ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Download className="w-4 h-4" />
            )}
            {downloadingPdf ? 'Downloading...' : 'Download PDF'}
          </button>
          {invoice.status === 'draft' && (
            <button onClick={handleDelete} className="btn-danger">
              <Trash2 className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Client & Dates */}
          <div className="card p-5">
            <div className="grid grid-cols-2 gap-6">
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Bill To</h3>
                {invoice.client ? (
                  <div>
                    <p className="font-medium text-gray-900">{invoice.client.name}</p>
                    {invoice.client.email && (
                      <p className="text-sm text-gray-500">{invoice.client.email}</p>
                    )}
                    {invoice.client.vat_number && (
                      <p className="text-sm text-gray-500">VAT: {invoice.client.vat_number}</p>
                    )}
                  </div>
                ) : (
                  <p className="text-gray-400 italic">No client selected</p>
                )}
              </div>
              
              <div className="text-right">
                <div className="mb-3">
                  <p className="text-sm text-gray-500">Issue Date</p>
                  <p className="font-medium">{formatDate(invoice.issue_date)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Due Date</p>
                  <p className="font-medium">{formatDate(invoice.due_date)}</p>
                </div>
              </div>
            </div>
          </div>
          
          {/* Line Items */}
          <div className="card">
            <div className="px-5 py-4 border-b border-gray-200">
              <h3 className="font-medium text-gray-900">Line Items</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                      Description
                    </th>
                    <th className="px-5 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      Qty
                    </th>
                    <th className="px-5 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      Unit Price
                    </th>
                    <th className="px-5 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                      Total
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {invoice.items.map((item) => (
                    <tr key={item.id}>
                      <td className="px-5 py-4">
                        <p className="text-sm text-gray-900">{item.description}</p>
                      </td>
                      <td className="px-5 py-4 text-right">
                        <p className="text-sm text-gray-900 tabular-nums">{item.quantity}</p>
                      </td>
                      <td className="px-5 py-4 text-right">
                        <p className="text-sm text-gray-900 tabular-nums">
                          {formatCurrency(item.unit_price, invoice.currency)}
                        </p>
                      </td>
                      <td className="px-5 py-4 text-right">
                        <p className="text-sm font-medium text-gray-900 tabular-nums">
                          {formatCurrency(item.line_total, invoice.currency)}
                        </p>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          
          {/* Notes */}
          {(invoice.notes || invoice.internal_notes) && (
            <div className="card p-5">
              {invoice.notes && (
                <div className="mb-4">
                  <h3 className="text-sm font-medium text-gray-500 mb-1">Notes</h3>
                  <p className="text-sm text-gray-900 whitespace-pre-wrap">{invoice.notes}</p>
                </div>
              )}
              {invoice.internal_notes && (
                <div>
                  <h3 className="text-sm font-medium text-gray-500 mb-1">Internal Notes</h3>
                  <p className="text-sm text-gray-600 whitespace-pre-wrap italic">
                    {invoice.internal_notes}
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
        
        {/* Sidebar - Summary */}
        <div className="lg:col-span-1">
          <div className="card p-5 sticky top-6">
            <h3 className="font-medium text-gray-900 mb-4">Invoice Summary</h3>
            
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">Subtotal</span>
                <span className="font-medium tabular-nums">
                  {formatCurrency(invoice.subtotal, invoice.currency)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-500">VAT ({invoice.vat_rate}%)</span>
                <span className="font-medium tabular-nums">
                  {formatCurrency(invoice.vat_amount, invoice.currency)}
                </span>
              </div>
              {invoice.discount_amount > 0 && (
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Discount</span>
                  <span className="font-medium tabular-nums text-success-600">
                    -{formatCurrency(invoice.discount_amount, invoice.currency)}
                  </span>
                </div>
              )}
              <div className="pt-3 border-t border-gray-200">
                <div className="flex justify-between">
                  <span className="text-base font-medium text-gray-900">Total</span>
                  <span className="text-xl font-semibold text-gray-900 tabular-nums">
                    {formatCurrency(invoice.total, invoice.currency)}
                  </span>
                </div>
              </div>
              
              {invoice.paid_amount > 0 && (
                <div className="pt-3 border-t border-gray-200 space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-500">Paid</span>
                    <span className="font-medium text-success-600 tabular-nums">
                      {formatCurrency(invoice.paid_amount, invoice.currency)}
                    </span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-500">Balance Due</span>
                    <span className="font-medium tabular-nums">
                      {formatCurrency(invoice.total - invoice.paid_amount, invoice.currency)}
                    </span>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
