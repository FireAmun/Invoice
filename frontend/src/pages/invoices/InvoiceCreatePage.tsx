import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm, useFieldArray } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useQuery, useMutation } from '@tanstack/react-query'
import api, { PaginatedResponse } from '@/lib/api'
import { formatCurrency } from '@/lib/utils'
import type { Client, Invoice, InvoiceCreate } from '@/types'
import { ArrowLeft, Plus, Trash2, Save } from 'lucide-react'

const invoiceItemSchema = z.object({
  description: z.string().min(1, 'Description is required'),
  quantity: z.coerce.number().min(0.01, 'Quantity must be greater than 0'),
  unit_price: z.coerce.number().min(0, 'Price must be 0 or greater'),
  discount_percent: z.coerce.number().min(0).max(100).default(0),
  vat_rate: z.coerce.number().min(0).max(100).default(15),
})

const invoiceSchema = z.object({
  client_id: z.string().optional(),
  issue_date: z.string().min(1, 'Issue date is required'),
  due_date: z.string().min(1, 'Due date is required'),
  notes: z.string().optional(),
  internal_notes: z.string().optional(),
  items: z.array(invoiceItemSchema).min(1, 'At least one item is required'),
})

type InvoiceFormData = z.infer<typeof invoiceSchema>

export default function InvoiceCreatePage() {
  const navigate = useNavigate()
  const [error, setError] = useState<string | null>(null)
  
  // Fetch clients for dropdown
  const { data: clientsData } = useQuery({
    queryKey: ['clients'],
    queryFn: async () => {
      const res = await api.get<PaginatedResponse<Client>>('/clients', {
        params: { page_size: 100, is_active: true },
      })
      return res.data
    },
  })
  
  // Form setup
  const {
    register,
    handleSubmit,
    control,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<InvoiceFormData>({
    resolver: zodResolver(invoiceSchema),
    defaultValues: {
      issue_date: new Date().toISOString().split('T')[0],
      due_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      items: [{ description: '', quantity: 1, unit_price: 0, discount_percent: 0, vat_rate: 15 }],
    },
  })
  
  const { fields, append, remove } = useFieldArray({
    control,
    name: 'items',
  })
  
  // Watch items for real-time totals
  const items = watch('items')
  
  // Calculate totals
  const calculateTotals = () => {
    let subtotal = 0
    items.forEach((item) => {
      const lineTotal = (item.quantity || 0) * (item.unit_price || 0)
      const discount = lineTotal * ((item.discount_percent || 0) / 100)
      subtotal += lineTotal - discount
    })
    const vatAmount = subtotal * 0.15
    const total = subtotal + vatAmount
    return { subtotal, vatAmount, total }
  }
  
  const { subtotal, vatAmount, total } = calculateTotals()
  
  // Create invoice mutation
  const createMutation = useMutation({
    mutationFn: async (data: InvoiceCreate) => {
      const res = await api.post<Invoice>('/invoices', data)
      return res.data
    },
    onSuccess: (invoice) => {
      navigate(`/invoices/${invoice.id}`)
    },
    onError: (err: any) => {
      setError(err.response?.data?.detail || 'Failed to create invoice')
    },
  })
  
  const onSubmit = (data: InvoiceFormData) => {
    setError(null)
    createMutation.mutate({
      client_id: data.client_id || undefined,
      issue_date: data.issue_date,
      due_date: data.due_date,
      notes: data.notes,
      internal_notes: data.internal_notes,
      items: data.items.map((item) => ({
        description: item.description,
        quantity: item.quantity,
        unit_price: item.unit_price,
        discount_percent: item.discount_percent,
        vat_rate: item.vat_rate,
      })),
    })
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => navigate('/invoices')}
          className="p-2 -ml-2 text-gray-400 hover:text-gray-500"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex-1">
          <h1 className="text-2xl font-semibold text-gray-900">Create Invoice</h1>
          <p className="mt-1 text-sm text-gray-500">
            Fill in the details to create a new invoice
          </p>
        </div>
      </div>
      
      {error && (
        <div className="bg-error-50 border border-error-200 text-error-700 px-4 py-3 rounded-md text-sm">
          {error}
        </div>
      )}
      
      <form onSubmit={handleSubmit(onSubmit)}>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main form */}
          <div className="lg:col-span-2 space-y-6">
            {/* Client & Dates */}
            <div className="card p-5">
              <h2 className="text-lg font-medium text-gray-900 mb-4">Invoice Details</h2>
              
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="sm:col-span-2">
                  <label className="label">Client</label>
                  <select {...register('client_id')} className="input">
                    <option value="">Select a client (optional)</option>
                    {clientsData?.items.map((client) => (
                      <option key={client.id} value={client.id}>
                        {client.name}
                      </option>
                    ))}
                  </select>
                </div>
                
                <div>
                  <label className="label">Issue Date *</label>
                  <input
                    {...register('issue_date')}
                    type="date"
                    className={`input ${errors.issue_date ? 'input-error' : ''}`}
                  />
                  {errors.issue_date && (
                    <p className="mt-1 text-sm text-error-600">{errors.issue_date.message}</p>
                  )}
                </div>
                
                <div>
                  <label className="label">Due Date *</label>
                  <input
                    {...register('due_date')}
                    type="date"
                    className={`input ${errors.due_date ? 'input-error' : ''}`}
                  />
                  {errors.due_date && (
                    <p className="mt-1 text-sm text-error-600">{errors.due_date.message}</p>
                  )}
                </div>
              </div>
            </div>
            
            {/* Line Items */}
            <div className="card p-5">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-medium text-gray-900">Line Items</h2>
                <button
                  type="button"
                  onClick={() => append({ description: '', quantity: 1, unit_price: 0, discount_percent: 0, vat_rate: 15 })}
                  className="btn-secondary text-sm"
                >
                  <Plus className="w-4 h-4" />
                  Add Item
                </button>
              </div>
              
              {errors.items && typeof errors.items === 'object' && 'message' in errors.items && (
                <p className="mb-4 text-sm text-error-600">{errors.items.message as string}</p>
              )}
              
              <div className="space-y-4">
                {fields.map((field, index) => {
                  const item = items[index]
                  const lineTotal = (item?.quantity || 0) * (item?.unit_price || 0)
                  const discount = lineTotal * ((item?.discount_percent || 0) / 100)
                  const itemTotal = lineTotal - discount
                  
                  return (
                    <div key={field.id} className="p-4 bg-gray-50 rounded-lg">
                      <div className="grid grid-cols-12 gap-3">
                        <div className="col-span-12 sm:col-span-5">
                          <label className="label text-xs">Description</label>
                          <input
                            {...register(`items.${index}.description`)}
                            className={`input ${errors.items?.[index]?.description ? 'input-error' : ''}`}
                            placeholder="Service or product description"
                          />
                        </div>
                        
                        <div className="col-span-4 sm:col-span-2">
                          <label className="label text-xs">Qty</label>
                          <input
                            {...register(`items.${index}.quantity`)}
                            type="number"
                            step="0.01"
                            min="0.01"
                            className={`input ${errors.items?.[index]?.quantity ? 'input-error' : ''}`}
                          />
                        </div>
                        
                        <div className="col-span-4 sm:col-span-2">
                          <label className="label text-xs">Unit Price</label>
                          <input
                            {...register(`items.${index}.unit_price`)}
                            type="number"
                            step="0.01"
                            min="0"
                            className={`input ${errors.items?.[index]?.unit_price ? 'input-error' : ''}`}
                          />
                        </div>
                        
                        <div className="col-span-3 sm:col-span-2">
                          <label className="label text-xs">Total</label>
                          <p className="py-2 text-sm font-medium tabular-nums">
                            {formatCurrency(itemTotal)}
                          </p>
                        </div>
                        
                        <div className="col-span-1 flex items-end justify-end">
                          {fields.length > 1 && (
                            <button
                              type="button"
                              onClick={() => remove(index)}
                              className="p-2 text-gray-400 hover:text-error-600"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>
            
            {/* Notes */}
            <div className="card p-5">
              <h2 className="text-lg font-medium text-gray-900 mb-4">Notes</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="label">Notes to Client</label>
                  <textarea
                    {...register('notes')}
                    rows={3}
                    className="input"
                    placeholder="Payment terms, bank details, etc."
                  />
                </div>
                
                <div>
                  <label className="label">Internal Notes</label>
                  <textarea
                    {...register('internal_notes')}
                    rows={2}
                    className="input"
                    placeholder="Private notes (not visible on invoice)"
                  />
                </div>
              </div>
            </div>
          </div>
          
          {/* Sidebar - Totals */}
          <div className="lg:col-span-1">
            <div className="card p-5 sticky top-6">
              <h2 className="text-lg font-medium text-gray-900 mb-4">Summary</h2>
              
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">Subtotal</span>
                  <span className="font-medium tabular-nums">{formatCurrency(subtotal)}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">VAT (15%)</span>
                  <span className="font-medium tabular-nums">{formatCurrency(vatAmount)}</span>
                </div>
                <div className="pt-3 border-t border-gray-200">
                  <div className="flex justify-between">
                    <span className="text-base font-medium text-gray-900">Total</span>
                    <span className="text-xl font-semibold text-gray-900 tabular-nums">
                      {formatCurrency(total)}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 text-right mt-1">SAR</p>
                </div>
              </div>
              
              <div className="mt-6 space-y-3">
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="btn-primary w-full"
                >
                  <Save className="w-4 h-4" />
                  {isSubmitting ? 'Creating...' : 'Create Invoice'}
                </button>
                <button
                  type="button"
                  onClick={() => navigate('/invoices')}
                  className="btn-secondary w-full"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      </form>
    </div>
  )
}
