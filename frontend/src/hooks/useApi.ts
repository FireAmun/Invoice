import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api, { PaginatedResponse } from '@/lib/api'
import type { 
  Client, 
  ClientCreate, 
  Invoice, 
  InvoiceCreate, 
  InvoiceListItem,
  InvoiceUpdate,
  User
} from '@/types'

// ============ Client Hooks ============

export function useClients(params?: { search?: string; page?: number; page_size?: number }) {
  return useQuery({
    queryKey: ['clients', params],
    queryFn: async () => {
      const res = await api.get<PaginatedResponse<Client>>('/clients', { params })
      return res.data
    },
  })
}

export function useClient(id: string | undefined) {
  return useQuery({
    queryKey: ['client', id],
    queryFn: async () => {
      const res = await api.get<Client>(`/clients/${id}`)
      return res.data
    },
    enabled: !!id,
  })
}

export function useCreateClient() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (data: ClientCreate) => {
      const res = await api.post<Client>('/clients', data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
    },
  })
}

export function useUpdateClient() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async ({ id, data }: { id: string; data: Partial<ClientCreate> }) => {
      const res = await api.put<Client>(`/clients/${id}`, data)
      return res.data
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
      queryClient.invalidateQueries({ queryKey: ['client', variables.id] })
    },
  })
}

export function useDeleteClient() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/clients/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] })
    },
  })
}

// ============ Invoice Hooks ============

export function useInvoices(params?: { 
  search?: string
  status?: string
  page?: number
  page_size?: number 
}) {
  return useQuery({
    queryKey: ['invoices', params],
    queryFn: async () => {
      const res = await api.get<PaginatedResponse<InvoiceListItem>>('/invoices', { params })
      return res.data
    },
  })
}

export function useInvoice(id: string | undefined) {
  return useQuery({
    queryKey: ['invoice', id],
    queryFn: async () => {
      const res = await api.get<Invoice>(`/invoices/${id}`)
      return res.data
    },
    enabled: !!id,
  })
}

export function useCreateInvoice() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (data: InvoiceCreate) => {
      const res = await api.post<Invoice>('/invoices', data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
    },
  })
}

export function useUpdateInvoice() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async ({ id, data }: { id: string; data: InvoiceUpdate }) => {
      const res = await api.put<Invoice>(`/invoices/${id}`, data)
      return res.data
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
      queryClient.invalidateQueries({ queryKey: ['invoice', variables.id] })
    },
  })
}

export function useUpdateInvoiceStatus() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async ({ id, status }: { id: string; status: string }) => {
      const res = await api.post<Invoice>(`/invoices/${id}/status`, { status })
      return res.data
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
      queryClient.invalidateQueries({ queryKey: ['invoice', variables.id] })
    },
  })
}

export function useDeleteInvoice() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/invoices/${id}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['invoices'] })
    },
  })
}

// ============ User Hooks ============

export function useProfile() {
  return useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const res = await api.get<User>('/auth/me')
      return res.data
    },
  })
}
