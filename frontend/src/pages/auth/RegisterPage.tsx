import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import api from '@/lib/api'
import { useAuthStore } from '@/store/auth'
import type { TokenResponse, User } from '@/types'

const registerSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z
    .string()
    .min(8, 'Password must be at least 8 characters')
    .regex(/[A-Z]/, 'Password must contain at least one uppercase letter')
    .regex(/[a-z]/, 'Password must contain at least one lowercase letter')
    .regex(/[0-9]/, 'Password must contain at least one digit'),
  confirmPassword: z.string(),
  business_name: z.string().min(1, 'Business name is required'),
  vat_number: z
    .string()
    .optional()
    .refine((val) => !val || /^[0-9]{15}$/.test(val), {
      message: 'VAT number must be 15 digits',
    }),
  phone: z.string().optional(),
}).refine((data) => data.password === data.confirmPassword, {
  message: "Passwords don't match",
  path: ['confirmPassword'],
})

type RegisterForm = z.infer<typeof registerSchema>

export default function RegisterPage() {
  const navigate = useNavigate()
  const setAuth = useAuthStore((state) => state.setAuth)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterForm>({
    resolver: zodResolver(registerSchema),
  })
  
  const onSubmit = async (data: RegisterForm) => {
    setError(null)
    setIsLoading(true)
    
    try {
      // Register
      await api.post('/auth/register', {
        email: data.email,
        password: data.password,
        business_name: data.business_name,
        vat_number: data.vat_number || undefined,
        phone: data.phone || undefined,
      })
      
      // Login
      const tokenRes = await api.post<TokenResponse>('/auth/login', {
        email: data.email,
        password: data.password,
      })
      const { access_token, refresh_token } = tokenRes.data
      
      // Get user profile
      const userRes = await api.get<User>('/auth/me', {
        headers: { Authorization: `Bearer ${access_token}` },
      })
      
      // Save to store
      setAuth(userRes.data, access_token, refresh_token)
      
      // Navigate to dashboard
      navigate('/dashboard')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }
  
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
      <div>
        <h3 className="text-lg font-medium text-gray-900 text-center mb-6">
          Create your account
        </h3>
      </div>
      
      {error && (
        <div className="bg-error-50 border border-error-200 text-error-700 px-4 py-3 rounded-md text-sm">
          {error}
        </div>
      )}
      
      <div>
        <label htmlFor="email" className="label">
          Email address *
        </label>
        <input
          {...register('email')}
          type="email"
          autoComplete="email"
          className={`input ${errors.email ? 'input-error' : ''}`}
          placeholder="you@example.com"
        />
        {errors.email && (
          <p className="mt-1 text-sm text-error-600">{errors.email.message}</p>
        )}
      </div>
      
      <div>
        <label htmlFor="business_name" className="label">
          Business Name *
        </label>
        <input
          {...register('business_name')}
          type="text"
          className={`input ${errors.business_name ? 'input-error' : ''}`}
          placeholder="Your Company Name"
        />
        {errors.business_name && (
          <p className="mt-1 text-sm text-error-600">{errors.business_name.message}</p>
        )}
      </div>
      
      <div>
        <label htmlFor="vat_number" className="label">
          VAT Number (optional)
        </label>
        <input
          {...register('vat_number')}
          type="text"
          className={`input ${errors.vat_number ? 'input-error' : ''}`}
          placeholder="15-digit VAT number"
        />
        {errors.vat_number && (
          <p className="mt-1 text-sm text-error-600">{errors.vat_number.message}</p>
        )}
      </div>
      
      <div>
        <label htmlFor="phone" className="label">
          Phone (optional)
        </label>
        <input
          {...register('phone')}
          type="tel"
          className="input"
          placeholder="+966 5x xxx xxxx"
        />
      </div>
      
      <div>
        <label htmlFor="password" className="label">
          Password *
        </label>
        <input
          {...register('password')}
          type="password"
          autoComplete="new-password"
          className={`input ${errors.password ? 'input-error' : ''}`}
          placeholder="••••••••"
        />
        {errors.password && (
          <p className="mt-1 text-sm text-error-600">{errors.password.message}</p>
        )}
      </div>
      
      <div>
        <label htmlFor="confirmPassword" className="label">
          Confirm Password *
        </label>
        <input
          {...register('confirmPassword')}
          type="password"
          autoComplete="new-password"
          className={`input ${errors.confirmPassword ? 'input-error' : ''}`}
          placeholder="••••••••"
        />
        {errors.confirmPassword && (
          <p className="mt-1 text-sm text-error-600">{errors.confirmPassword.message}</p>
        )}
      </div>
      
      <div>
        <button
          type="submit"
          disabled={isLoading}
          className="btn-primary w-full"
        >
          {isLoading ? 'Creating account...' : 'Create account'}
        </button>
      </div>
      
      <div className="text-sm text-center">
        <span className="text-gray-600">Already have an account? </span>
        <Link to="/login" className="font-medium text-primary-600 hover:text-primary-500">
          Sign in
        </Link>
      </div>
    </form>
  )
}
