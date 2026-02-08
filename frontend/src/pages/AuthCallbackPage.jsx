import { useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function AuthCallbackPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { login } = useAuth()

  useEffect(() => {
    const hash = window.location.hash
    const params = new URLSearchParams(hash.replace('#', '?'))
    const token = params.get('token') || searchParams.get('token')
    const needsRole = params.get('needs_role') === 'true' || searchParams.get('needs_role') === 'true'

    if (token) {
      login(token)
      if (needsRole) {
        navigate('/role-select', { replace: true })
      } else {
        navigate('/dashboard', { replace: true })
      }
    } else {
      navigate('/login', { replace: true })
    }
  }, [login, navigate, searchParams])

  return (
    <div className="flex flex-col items-center justify-center min-h-[200px]">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mb-4" />
      <p className="text-gray-600">Completing sign in...</p>
    </div>
  )
}
