import { useState, useEffect } from 'react'
import { Outlet, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'

export default function Layout() {
  const { user, isAuthenticated, logout } = useAuth()
  const [notificationCount, setNotificationCount] = useState(0)

  useEffect(() => {
    if (user?.role === 'leaser') {
      api.get('/notifications/me').then(({ data }) => {
        setNotificationCount(data.filter((n) => n.status === 'pending').length)
      }).catch(() => setNotificationCount(0))
    }
  }, [user?.role])

  return (
    <div className="min-h-screen bg-black">
      <nav className="bg-black border-b border-[#222222] sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <Link to="/" className="flex items-center gap-2">
                <span className="text-2xl font-bold text-white tracking-tight">
                  SPOTSHARE
                </span>
              </Link>
            </div>
            <div className="flex items-center gap-6">
              <Link to="/" className="text-[#a0a0a0] hover:text-white font-medium transition-colors text-sm">
                HOME
              </Link>
              {isAuthenticated ? (
                <>
                  <Link to="/dashboard" className="text-[#a0a0a0] hover:text-white font-medium transition-colors text-sm">
                    DASHBOARD
                  </Link>
                  {user?.role === 'leaser' && (
                    <Link to="/dashboard/listings" className="text-[#a0a0a0] hover:text-white font-medium transition-colors flex items-center gap-2 text-sm">
                      LISTINGS
                      {notificationCount > 0 && (
                        <span className="px-2 py-0.5 bg-[#d6336c] text-white text-xs font-bold">
                          {notificationCount}
                        </span>
                      )}
                    </Link>
                  )}
                  {user?.role === 'buyer' && (
                    <Link to="/dashboard/map" className="text-[#a0a0a0] hover:text-white font-medium transition-colors text-sm">
                      FIND PARKING
                    </Link>
                  )}
                  <Link to="/role-select" className="text-[#a0a0a0] hover:text-white font-medium transition-colors text-sm">
                    SWITCH
                  </Link>
                  <span className="text-[#666666] text-sm">
                    {user?.name}
                  </span>
                  <button
                    onClick={logout}
                    className="text-[#a0a0a0] hover:text-white font-medium transition-colors text-sm"
                  >
                    LOGOUT
                  </button>
                </>
              ) : (
                <Link 
                  to="/login" 
                  className="px-6 py-2 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] transition-colors text-sm"
                >
                  LOGIN
                </Link>
              )}
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>
    </div>
  )
}
