// User Types
export interface User {
  id: string
  email: string
  business_name: string
  business_name_ar?: string
  vat_number?: string
  address?: string
  address_ar?: string
  phone?: string
  logo_path?: string
  is_active: boolean
  created_at: string
}

export interface UserSettings {
  id: string
  invoice_prefix: string
  next_invoice_number: number
  default_vat_rate: string
  default_currency: string
  default_payment_terms?: number
  language: string
  date_format: string
}

// Client Types
export interface Client {
  id: string
  name: string
  name_ar?: string
  email?: string
  phone?: string
  vat_number?: string
  address?: string
  address_ar?: string
  city?: string
  country?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ClientCreate {
  name: string
  name_ar?: string
  email?: string
  phone?: string
  vat_number?: string
  address?: string
  address_ar?: string
  city?: string
  country?: string
}

// Invoice Types
export interface InvoiceItem {
  id: string
  description: string
  description_ar?: string
  quantity: number
  unit?: string
  unit_price: number
  discount_percent: number
  vat_rate: number
  line_total: number
  sort_order: number
}

export interface InvoiceItemCreate {
  description: string
  description_ar?: string
  quantity: number
  unit?: string
  unit_price: number
  discount_percent?: number
  vat_rate?: number
}

export interface Invoice {
  id: string
  invoice_number: string
  client_id?: string
  client?: {
    id: string
    name: string
    email?: string
    vat_number?: string
  }
  issue_date: string
  due_date: string
  status: InvoiceStatus
  currency: string
  subtotal: number
  vat_rate: number
  vat_amount: number
  discount_amount: number
  total: number
  notes?: string
  internal_notes?: string
  pdf_path?: string
  pdf_status?: string
  paid_amount: number
  paid_at?: string
  payment_method?: string
  items: InvoiceItem[]
  created_at: string
  updated_at: string
  sent_at?: string
}

export interface InvoiceListItem {
  id: string
  invoice_number: string
  client_name?: string
  issue_date: string
  due_date: string
  status: InvoiceStatus
  total: number
  currency: string
  paid_amount: number
}

export interface InvoiceCreate {
  client_id?: string
  reference_upload_id?: string
  issue_date: string
  due_date: string
  currency?: string
  vat_rate?: number
  discount_amount?: number
  notes?: string
  internal_notes?: string
  items: InvoiceItemCreate[]
}

export interface InvoiceUpdate {
  client_id?: string
  issue_date?: string
  due_date?: string
  currency?: string
  vat_rate?: number
  discount_amount?: number
  notes?: string
  internal_notes?: string
  items?: InvoiceItemCreate[]
}

export type InvoiceStatus = 
  | 'draft'
  | 'sent'
  | 'viewed'
  | 'paid'
  | 'partially_paid'
  | 'overdue'
  | 'cancelled'

// Auth Types
export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
  business_name: string
  business_name_ar?: string
  vat_number?: string
  address?: string
  phone?: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

// Upload Types
export interface UploadReference {
  id: string
  original_filename: string
  file_size: number
  mime_type: string
  ocr_status?: string
  extracted_text?: string
  created_at: string
}
