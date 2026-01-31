import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import api from '@/lib/api'
import { useAuthStore } from '@/store/auth'
import type { TokenResponse, User } from '@/types'

const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(1, 'Password is required'),
})

type LoginForm = z.infer<typeof loginSchema>

export default function LoginPage() {
  const navigate = useNavigate()
  const setAuth = useAuthStore((state) => state.setAuth)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
  })
  
  const onSubmit = async (data: LoginForm) => {
    setError(null)
    setIsLoading(true)
    
    try {
      // Login
      const tokenRes = await api.post<TokenResponse>('/auth/login', data)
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
      setError(err.response?.data?.detail || 'Login failed. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }
  
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900 text-center mb-6">
          Sign in to your account
        </h3>
      </div>
      
      {error && (
        <div className="bg-error-50 border border-error-200 text-error-700 px-4 py-3 rounded-md text-sm">
          {error}
        </div>
      )}
      
      <div>
        <label htmlFor="email" className="label">
          Email address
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
        <label htmlFor="password" className="label">
          Password
        </label>
        <input
          {...register('password')}
          type="password"
          autoComplete="current-password"
          className={`input ${errors.password ? 'input-error' : ''}`}
          placeholder="••••••••"
        />
        {errors.password && (
          <p className="mt-1 text-sm text-error-600">{errors.password.message}</p>
        )}
      </div>
      
      <div>
        <button
          type="submit"
          disabled={isLoading}
          className="btn-primary w-full"
        >
          {isLoading ? 'Signing in...' : 'Sign in'}
        </button>
      </div>
      
      <div className="text-sm text-center">
        <span className="text-gray-600">Don't have an account? </span>
        <Link to="/register" className="font-medium text-primary-600 hover:text-primary-500">
          Register
        </Link>
      </div>
    </form>
  )
}
