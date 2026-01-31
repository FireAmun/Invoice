import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import api, { PaginatedResponse } from '@/lib/api'
import type { Client, ClientCreate } from '@/types'
import { Plus, Search, Edit, Trash2, X } from 'lucide-react'

const clientSchema = z.object({
  name: z.string().min(1, 'Name is required'),
  name_ar: z.string().optional(),
  email: z.string().email().optional().or(z.literal('')),
  phone: z.string().optional(),
  vat_number: z.string().optional(),
  address: z.string().optional(),
  city: z.string().optional(),
  country: z.string().optional(),
})

type ClientFormData = z.infer<typeof clientSchema>

export default function ClientsPage() {
  const queryClient = useQueryClient()
  const [searchTerm, setSearchTerm] = useState('')
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editingClient, setEditingClient] = useState<Client | null>(null)
  
  const { data, isLoading } = useQuery({
    queryKey: ['clients', searchTerm],
    queryFn: async () => {
      const params: Record<string, any> = { page_size: 100 }
      if (searchTerm) params.search = searchTerm
      
      const res = await api.get<PaginatedResponse<Client>>('/clients', { params })
      return res.data
    },
  })
  
  const createMutation = useMutation({
    mutationFn: async (data: ClientCreate) => {
      const res = await api.post<Client>('/clients', data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
      setIsModalOpen(false)
      reset()
    },
  })
  
  const updateMutation = useMutation({
    mutationFn: async ({ id, data }: { id: string; data: Partial<ClientCreate> }) => {
      const res = await api.put<Client>(`/clients/${id}`, data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
      setIsModalOpen(false)
      setEditingClient(null)
      reset()
    },
  })
  
  const deleteMutation = useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/clients/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
    },
  })
  
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ClientFormData>({
    resolver: zodResolver(clientSchema),
  })
  
  const openCreateModal = () => {
    setEditingClient(null)
    reset({})
    setIsModalOpen(true)
  }
  
  const openEditModal = (client: Client) => {
    setEditingClient(client)
    reset({
      name: client.name,
      name_ar: client.name_ar || '',
      email: client.email || '',
      phone: client.phone || '',
      vat_number: client.vat_number || '',
      address: client.address || '',
      city: client.city || '',
      country: client.country || '',
    })
    setIsModalOpen(true)
  }
  
  const onSubmit = (data: ClientFormData) => {
    const payload = {
      name: data.name,
      name_ar: data.name_ar || undefined,
      email: data.email || undefined,
      phone: data.phone || undefined,
      vat_number: data.vat_number || undefined,
      address: data.address || undefined,
      city: data.city || undefined,
      country: data.country || undefined,
    }
    
    if (editingClient) {
      updateMutation.mutate({ id: editingClient.id, data: payload })
    } else {
      createMutation.mutate(payload)
    }
  }
  
  const handleDelete = (client: Client) => {
    if (confirm(`Are you sure you want to delete "${client.name}"?`)) {
      deleteMutation.mutate(client.id)
    }
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Clients</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your customers and their information
          </p>
        </div>
        <button onClick={openCreateModal} className="btn-primary">
          <Plus className="w-4 h-4" />
          Add Client
        </button>
      </div>
      
      {/* Search */}
      <div className="card p-4">
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Search clients..."
            className="input pl-10"
          />
        </div>
      </div>
      
      {/* Client list */}
      <div className="card">
        {isLoading ? (
          <div className="p-8 text-center text-gray-500">Loading...</div>
        ) : data?.items.length === 0 ? (
          <div className="p-8 text-center">
            <h3 className="text-sm font-medium text-gray-900">No clients found</h3>
            <p className="mt-1 text-sm text-gray-500">
              {searchTerm ? 'Try a different search term.' : 'Get started by adding your first client.'}
            </p>
            {!searchTerm && (
              <div className="mt-4">
                <button onClick={openCreateModal} className="btn-primary">
                  <Plus className="w-4 h-4" />
                  Add Client
                </button>
              </div>
            )}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Name
                  </th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Email
                  </th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Phone
                  </th>
                  <th className="px-5 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    VAT Number
                  </th>
                  <th className="px-5 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data?.items.map((client) => (
                  <tr key={client.id} className="hover:bg-gray-50">
                    <td className="px-5 py-4">
                      <p className="text-sm font-medium text-gray-900">{client.name}</p>
                      {client.city && (
                        <p className="text-xs text-gray-500">{client.city}</p>
                      )}
                    </td>
                    <td className="px-5 py-4">
                      <p className="text-sm text-gray-500">{client.email || '—'}</p>
                    </td>
                    <td className="px-5 py-4">
                      <p className="text-sm text-gray-500">{client.phone || '—'}</p>
                    </td>
                    <td className="px-5 py-4">
                      <p className="text-sm text-gray-500 font-mono">{client.vat_number || '—'}</p>
                    </td>
                    <td className="px-5 py-4 text-right">
                      <button
                        onClick={() => openEditModal(client)}
                        className="text-gray-400 hover:text-gray-500 p-1"
                      >
                        <Edit className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(client)}
                        className="text-gray-400 hover:text-error-500 p-1 ml-2"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
      
      {/* Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex min-h-full items-end justify-center p-4 text-center sm:items-center sm:p-0">
            <div className="fixed inset-0 bg-gray-500 bg-opacity-75" onClick={() => setIsModalOpen(false)} />
            
            <div className="relative transform overflow-hidden rounded-lg bg-white text-left shadow-xl sm:my-8 sm:w-full sm:max-w-lg">
              <form onSubmit={handleSubmit(onSubmit)}>
                <div className="bg-white px-4 pb-4 pt-5 sm:p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg font-medium text-gray-900">
                      {editingClient ? 'Edit Client' : 'Add Client'}
                    </h3>
                    <button
                      type="button"
                      onClick={() => setIsModalOpen(false)}
                      className="text-gray-400 hover:text-gray-500"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  </div>
                  
                  <div className="space-y-4">
                    <div>
                      <label className="label">Name *</label>
                      <input
                        {...register('name')}
                        className={`input ${errors.name ? 'input-error' : ''}`}
                      />
                      {errors.name && (
                        <p className="mt-1 text-sm text-error-600">{errors.name.message}</p>
                      )}
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="label">Email</label>
                        <input
                          {...register('email')}
                          type="email"
                          className={`input ${errors.email ? 'input-error' : ''}`}
                        />
                      </div>
                      <div>
                        <label className="label">Phone</label>
                        <input {...register('phone')} className="input" />
                      </div>
                    </div>
                    
                    <div>
                      <label className="label">VAT Number</label>
                      <input {...register('vat_number')} className="input" placeholder="15-digit VAT number" />
                    </div>
                    
                    <div>
                      <label className="label">Address</label>
                      <textarea {...register('address')} rows={2} className="input" />
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="label">City</label>
                        <input {...register('city')} className="input" />
                      </div>
                      <div>
                        <label className="label">Country</label>
                        <input {...register('country')} className="input" defaultValue="Saudi Arabia" />
                      </div>
                    </div>
                  </div>
                </div>
                
                <div className="bg-gray-50 px-4 py-3 sm:flex sm:flex-row-reverse sm:px-6 gap-2">
                  <button type="submit" disabled={isSubmitting} className="btn-primary">
                    {isSubmitting ? 'Saving...' : editingClient ? 'Update' : 'Create'}
                  </button>
                  <button type="button" onClick={() => setIsModalOpen(false)} className="btn-secondary">
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
