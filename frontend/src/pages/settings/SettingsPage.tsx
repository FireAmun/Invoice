import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import api from '@/lib/api'
import { Building, FileText, Upload, Save } from 'lucide-react'

// Schemas
const profileSchema = z.object({
  business_name: z.string().min(1, 'Business name is required'),
  business_name_ar: z.string().optional(),
  email: z.string().email(),
  phone: z.string().optional(),
  address: z.string().optional(),
  address_ar: z.string().optional(),
  city: z.string().optional(),
  country: z.string().optional(),
  vat_number: z.string().optional(),
  website: z.string().optional(),
})

const invoiceSettingsSchema = z.object({
  invoice_prefix: z.string().min(1, 'Prefix is required'),
  next_invoice_number: z.coerce.number().min(1),
  default_currency: z.string().min(1),
  default_vat_rate: z.coerce.number().min(0).max(100),
  default_payment_terms_days: z.coerce.number().min(1).max(365),
  default_notes: z.string().optional(),
})

type ProfileForm = z.infer<typeof profileSchema>
type InvoiceSettingsForm = z.infer<typeof invoiceSettingsSchema>

export default function SettingsPage() {
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState<'profile' | 'invoices'>('profile')
  const [logoUploading, setLogoUploading] = useState(false)
  
  // Fetch profile
  const { data: profile } = useQuery({
    queryKey: ['settings', 'profile'],
    queryFn: async () => {
      const res = await api.get('/settings/profile')
      return res.data
    },
  })
  
  // Fetch invoice settings
  const { data: invoiceSettings } = useQuery({
    queryKey: ['settings', 'invoice'],
    queryFn: async () => {
      const res = await api.get('/settings/invoice-settings')
      return res.data
    },
  })
  
  // Profile form
  const profileForm = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    values: profile ? {
      business_name: profile.business_name || '',
      business_name_ar: profile.business_name_ar || '',
      email: profile.email || '',
      phone: profile.phone || '',
      address: profile.address || '',
      address_ar: profile.address_ar || '',
      city: profile.city || '',
      country: profile.country || 'Saudi Arabia',
      vat_number: profile.vat_number || '',
      website: profile.website || '',
    } : undefined,
  })
  
  // Invoice settings form
  const invoiceForm = useForm<InvoiceSettingsForm>({
    resolver: zodResolver(invoiceSettingsSchema),
    values: invoiceSettings ? {
      invoice_prefix: invoiceSettings.invoice_prefix || 'INV-',
      next_invoice_number: invoiceSettings.next_invoice_number || 1,
      default_currency: invoiceSettings.default_currency || 'SAR',
      default_vat_rate: invoiceSettings.default_vat_rate || 15,
      default_payment_terms_days: invoiceSettings.default_payment_terms_days || 30,
      default_notes: invoiceSettings.default_notes || '',
    } : undefined,
  })
  
  // Mutations
  const updateProfileMutation = useMutation({
    mutationFn: async (data: ProfileForm) => {
      const res = await api.put('/settings/profile', data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['settings', 'profile'] })
      alert('Profile updated successfully!')
    },
  })
  
  const updateInvoiceSettingsMutation = useMutation({
    mutationFn: async (data: InvoiceSettingsForm) => {
      const res = await api.put('/settings/invoice-settings', data)
      return res.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['settings', 'invoice'] })
      alert('Invoice settings updated successfully!')
    },
  })
  
  const handleLogoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    
    setLogoUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      await api.post('/settings/logo', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      queryClient.invalidateQueries({ queryKey: ['settings', 'profile'] })
      alert('Logo uploaded successfully!')
    } catch (err) {
      alert('Failed to upload logo')
    } finally {
      setLogoUploading(false)
    }
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-semibold text-gray-900">Settings</h1>
        <p className="mt-1 text-sm text-gray-500">
          Manage your business profile and invoice preferences
        </p>
      </div>
      
      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab('profile')}
            className={`py-4 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'profile'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Building className="w-4 h-4 inline mr-2" />
            Business Profile
          </button>
          <button
            onClick={() => setActiveTab('invoices')}
            className={`py-4 px-1 border-b-2 font-medium text-sm ${
              activeTab === 'invoices'
                ? 'border-primary-500 text-primary-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <FileText className="w-4 h-4 inline mr-2" />
            Invoice Settings
          </button>
        </nav>
      </div>
      
      {/* Profile Tab */}
      {activeTab === 'profile' && (
        <form onSubmit={profileForm.handleSubmit((data) => updateProfileMutation.mutate(data))}>
          <div className="card p-6 space-y-6">
            {/* Logo upload */}
            <div>
              <label className="label">Business Logo</label>
              <div className="flex items-center gap-4">
                <div className="w-20 h-20 bg-gray-100 rounded-lg flex items-center justify-center overflow-hidden">
                  {profile?.logo_path ? (
                    <img src={`/api/v1/uploads/${profile.logo_path}`} alt="Logo" className="w-full h-full object-cover" />
                  ) : (
                    <Building className="w-8 h-8 text-gray-400" />
                  )}
                </div>
                <div>
                  <label className="btn-secondary cursor-pointer">
                    <Upload className="w-4 h-4" />
                    {logoUploading ? 'Uploading...' : 'Upload Logo'}
                    <input
                      type="file"
                      accept="image/png,image/jpeg,image/svg+xml"
                      onChange={handleLogoUpload}
                      className="hidden"
                    />
                  </label>
                  <p className="text-xs text-gray-500 mt-1">PNG, JPG or SVG (max 2MB)</p>
                </div>
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Business Name (English) *</label>
                <input {...profileForm.register('business_name')} className="input" />
                {profileForm.formState.errors.business_name && (
                  <p className="text-sm text-error-600">{profileForm.formState.errors.business_name.message}</p>
                )}
              </div>
              <div>
                <label className="label">Business Name (Arabic)</label>
                <input {...profileForm.register('business_name_ar')} className="input" dir="rtl" />
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Email *</label>
                <input {...profileForm.register('email')} type="email" className="input" />
              </div>
              <div>
                <label className="label">Phone</label>
                <input {...profileForm.register('phone')} className="input" placeholder="+966 5x xxx xxxx" />
              </div>
            </div>
            
            <div>
              <label className="label">VAT Number</label>
              <input {...profileForm.register('vat_number')} className="input" placeholder="15-digit VAT number" />
              <p className="text-xs text-gray-500 mt-1">Required for ZATCA QR code generation</p>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Address (English)</label>
                <textarea {...profileForm.register('address')} rows={2} className="input" />
              </div>
              <div>
                <label className="label">Address (Arabic)</label>
                <textarea {...profileForm.register('address_ar')} rows={2} className="input" dir="rtl" />
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="label">City</label>
                <input {...profileForm.register('city')} className="input" />
              </div>
              <div>
                <label className="label">Country</label>
                <input {...profileForm.register('country')} className="input" />
              </div>
              <div>
                <label className="label">Website</label>
                <input {...profileForm.register('website')} className="input" placeholder="https://" />
              </div>
            </div>
            
            <div className="flex justify-end">
              <button type="submit" className="btn-primary" disabled={updateProfileMutation.isPending}>
                <Save className="w-4 h-4" />
                {updateProfileMutation.isPending ? 'Saving...' : 'Save Profile'}
              </button>
            </div>
          </div>
        </form>
      )}
      
      {/* Invoice Settings Tab */}
      {activeTab === 'invoices' && (
        <form onSubmit={invoiceForm.handleSubmit((data) => updateInvoiceSettingsMutation.mutate(data))}>
          <div className="card p-6 space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="label">Invoice Number Prefix *</label>
                <input {...invoiceForm.register('invoice_prefix')} className="input" placeholder="INV-" />
                <p className="text-xs text-gray-500 mt-1">e.g., INV-, INVOICE-2024-</p>
              </div>
              <div>
                <label className="label">Next Invoice Number *</label>
                <input {...invoiceForm.register('next_invoice_number')} type="number" min="1" className="input" />
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="label">Default Currency *</label>
                <select {...invoiceForm.register('default_currency')} className="input">
                  <option value="SAR">SAR - Saudi Riyal</option>
                  <option value="USD">USD - US Dollar</option>
                  <option value="EUR">EUR - Euro</option>
                  <option value="GBP">GBP - British Pound</option>
                  <option value="AED">AED - UAE Dirham</option>
                </select>
              </div>
              <div>
                <label className="label">Default VAT Rate (%) *</label>
                <input {...invoiceForm.register('default_vat_rate')} type="number" step="0.1" className="input" />
              </div>
              <div>
                <label className="label">Payment Terms (days) *</label>
                <input {...invoiceForm.register('default_payment_terms_days')} type="number" min="1" className="input" />
              </div>
            </div>
            
            <div>
              <label className="label">Default Invoice Notes</label>
              <textarea
                {...invoiceForm.register('default_notes')}
                rows={4}
                className="input"
                placeholder="Payment terms, bank details, thank you message..."
              />
              <p className="text-xs text-gray-500 mt-1">These notes will be added to every new invoice</p>
            </div>
            
            <div className="flex justify-end">
              <button type="submit" className="btn-primary" disabled={updateInvoiceSettingsMutation.isPending}>
                <Save className="w-4 h-4" />
                {updateInvoiceSettingsMutation.isPending ? 'Saving...' : 'Save Settings'}
              </button>
            </div>
          </div>
        </form>
      )}
    </div>
  )
}
