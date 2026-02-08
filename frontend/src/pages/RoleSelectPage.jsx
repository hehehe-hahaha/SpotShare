import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'

export default function RoleSelectPage() {
  const { user, refreshUser } = useAuth()
  const [selected, setSelected] = useState(user?.role ?? null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  const isSwitching = !!user?.role

  useEffect(() => {
    if (user?.role && !selected) setSelected(user.role)
  }, [user?.role, selected])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!selected) return
    setLoading(true)
    setError(null)
    try {
      await api.patch('/auth/me/role', { role: selected })
      await refreshUser()
      navigate('/dashboard', { replace: true })
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update role')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">
          SPOTSHARE
        </h1>
        <h2 className="text-2xl font-bold text-white mb-3">
          {isSwitching ? 'Switch Your Role' : 'Choose Your Role'}
        </h2>
        <p className="text-[#a0a0a0]">
          {isSwitching
            ? `Currently ${user?.role}. Switch to use SpotShare differently.`
            : `Welcome, ${user?.name}! How would you like to use SpotShare?`}
        </p>
      </div>
      
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid md:grid-cols-2 gap-6">
          <label
            className={`flex flex-col items-center gap-4 p-8 border cursor-pointer transition-all ${
              selected === 'buyer'
                ? 'border-[#d6336c] bg-[#111111]'
                : 'border-[#222222] bg-[#0a0a0a] hover:border-[#333333]'
            }`}
          >
            <input
              type="radio"
              name="role"
              value="buyer"
              checked={selected === 'buyer'}
              onChange={(e) => setSelected(e.target.value)}
              className="sr-only"
            />
            <div className="text-5xl">🎫</div>
            <div className="text-center">
              <span className="font-bold text-xl text-white block mb-2">Festival Goer</span>
              <p className="text-sm text-[#a0a0a0]">Find and book parking near music events</p>
            </div>
            {selected === 'buyer' && (
              <div className="mt-2 px-3 py-1 bg-[#d6336c] text-white text-xs font-bold">
                SELECTED
              </div>
            )}
          </label>
          
          <label
            className={`flex flex-col items-center gap-4 p-8 border cursor-pointer transition-all ${
              selected === 'leaser'
                ? 'border-[#d6336c] bg-[#111111]'
                : 'border-[#222222] bg-[#0a0a0a] hover:border-[#333333]'
            }`}
          >
            <input
              type="radio"
              name="role"
              value="leaser"
              checked={selected === 'leaser'}
              onChange={(e) => setSelected(e.target.value)}
              className="sr-only"
            />
            <div className="text-5xl">🏠</div>
            <div className="text-center">
              <span className="font-bold text-xl text-white block mb-2">Spot Owner</span>
              <p className="text-sm text-[#a0a0a0]">List your parking spot and earn money</p>
            </div>
            {selected === 'leaser' && (
              <div className="mt-2 px-3 py-1 bg-[#d6336c] text-white text-xs font-bold">
                SELECTED
              </div>
            )}
          </label>
        </div>
        
        {error && (
          <div className="p-4 bg-[#d6336c]/10 border border-[#d6336c]">
            <p className="text-sm text-[#d6336c]">{error}</p>
          </div>
        )}
        
        <button
          type="submit"
          disabled={!selected || loading}
          className="w-full py-4 px-6 bg-[#d6336c] text-white font-bold text-lg hover:bg-[#e8467c] disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Updating...' : isSwitching ? 'Switch Role' : 'Continue'}
        </button>
      </form>
      
      <div className="mt-8 text-center">
        <p className="text-sm text-[#666666]">You can switch roles anytime from your dashboard</p>
      </div>
    </div>
  )
}
