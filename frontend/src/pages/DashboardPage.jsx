import { useState, useEffect } from 'react'
import { Navigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import BadgeDisplay from '../components/BadgeDisplay'

function formatEventDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [notifications, setNotifications] = useState([])
  const [loadingNotifs, setLoadingNotifs] = useState(false)
  const [actingId, setActingId] = useState(null)
  const [bookings, setBookings] = useState([])
  const [loadingBookings, setLoadingBookings] = useState(false)

  const fetchBookings = async () => {
    if (user?.role !== 'leaser') return
    setLoadingBookings(true)
    try {
      const { data } = await api.get('/bookings/me')
      setBookings(data)
    } catch {
      setBookings([])
    } finally {
      setLoadingBookings(false)
    }
  }

  const fetchNotifications = async () => {
    if (user?.role !== 'leaser') return
    setLoadingNotifs(true)
    try {
      const { data } = await api.get('/notifications/me')
      setNotifications(data)
    } catch {
      setNotifications([])
    } finally {
      setLoadingNotifs(false)
    }
  }

  useEffect(() => {
    if (user?.role === 'leaser') {
      fetchNotifications()
      fetchBookings()
    }
  }, [user?.role])

  const handleAcceptDecline = async (notificationId, action) => {
    setActingId(notificationId)
    try {
      await api.patch(`/notifications/${notificationId}`, { action })
      setNotifications((prev) => prev.filter((n) => n.id !== notificationId))
    } catch (err) {
      console.error('Failed to respond:', err)
    } finally {
      setActingId(null)
    }
  }

  if (!user?.role) {
    return <Navigate to="/role-select" replace />
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">
          {user.role === 'leaser' ? 'Spot Owner' : 'Festival Goer'} Dashboard
        </h1>
        <p className="text-[#a0a0a0] text-lg">
          Welcome back, <span className="text-white font-semibold">{user.name}</span>
        </p>
      </div>
      {user.role === 'leaser' ? (
        <div className="space-y-6">
          <div className="bg-[#111111] border border-[#222222] p-6">
            <p className="text-[#a0a0a0] mb-4">
              Manage your parking listings and view bookings.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link
                to="/dashboard/listings"
                className="inline-block px-6 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] transition-colors"
              >
                My Listings
              </Link>
              <Link
                to="/dashboard/bookings"
                className="inline-block px-6 py-3 bg-transparent text-white border border-[#222222] hover:border-white transition-colors"
              >
                My Bookings
              </Link>
            </div>
          </div>

          <div className="bg-[#111111] border border-[#222222] p-6">
            <h2 className="text-xl font-bold text-white mb-2 flex items-center gap-2">
              Event Notifications
              {notifications.length > 0 && (
                <span className="px-2 py-1 bg-[#d6336c] text-white text-xs font-bold">
                  {notifications.length}
                </span>
              )}
            </h2>
            <p className="text-sm text-[#a0a0a0] mb-4">
              Events near your listings. Accept to make your spots visible.
            </p>

            {loadingNotifs ? (
              <p className="text-[#a0a0a0]">Loading...</p>
            ) : notifications.length === 0 ? (
              <div className="text-center py-8">
                <div className="w-16 h-16 rounded-full bg-gradient-to-br from-[#ff006e] to-[#8b5cf6] opacity-20 mx-auto mb-4"></div>
                <p className="text-[#a0a0a0]">No pending events.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {notifications.map((n) => (
                  <div
                    key={n.id}
                    className="p-5 bg-[#1a1a1a] border-2 border-[#ff006e]/30 hover:border-[#ff006e] transition-colors"
                  >
                    <div className="flex justify-between items-start gap-4">
                      <div className="flex-1">
                        <h3 className="font-black text-white text-lg mb-2 uppercase tracking-wide">
                          {n.event_name}
                        </h3>
                        <p className="text-sm text-[#a0a0a0] mt-1">
                          {formatEventDate(n.event_date)}
                        </p>
                        <p className="text-xs text-[#a0a0a0] mt-1">
                          {n.venue_address}
                        </p>
                        {n.distance_miles != null && (
                          <p className="text-sm text-[#ff006e] font-bold mt-2">
                            {n.distance_miles} mi away
                          </p>
                        )}
                      </div>
                      <div className="flex flex-col gap-2 shrink-0">
                        <button
                          onClick={() => handleAcceptDecline(n.id, 'accept')}
                          disabled={actingId === n.id}
                          className="px-4 py-2 text-sm bg-[#ff006e] text-white font-black uppercase tracking-wider hover:bg-[#ff4d9f] disabled:opacity-50 transition-colors"
                        >
                          {actingId === n.id ? '...' : 'Accept'}
                        </button>
                        <button
                          onClick={() => handleAcceptDecline(n.id, 'decline')}
                          disabled={actingId === n.id}
                          className="px-4 py-2 text-sm bg-transparent border-2 border-[#a0a0a0] text-[#a0a0a0] font-black uppercase tracking-wider hover:bg-[#a0a0a0] hover:text-[#0a0a0a] disabled:opacity-50 transition-colors"
                        >
                          Decline
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="bg-[#111111] border border-[#222222] p-6 mt-6">
            <h2 className="text-xl font-bold text-white mb-2 flex items-center gap-2">
              My Bookings
              {bookings.length > 0 && (
                <span className="px-2 py-1 bg-[#d6336c] text-white text-xs font-bold">
                  {bookings.length}
                </span>
              )}
            </h2>
            <p className="text-sm text-[#a0a0a0] mb-4">
              Spots buyers have reserved.
            </p>
            {loadingBookings ? (
              <p className="text-[#a0a0a0]">Loading...</p>
            ) : bookings.length === 0 ? (
              <div className="text-center py-8">
                <p className="text-[#666666]">No bookings yet.</p>
              </div>
            ) : (
              <div className="space-y-3">
                {bookings.slice(0, 3).map((b) => (
                  <div
                    key={b.id}
                    className="p-4 bg-[#0a0a0a] border border-[#222222] hover:border-[#333333] transition-colors"
                  >
                    <h3 className="font-bold text-white mb-1">
                      {b.event_name}
                    </h3>
                    <p className="text-sm text-[#a0a0a0] mt-1">{b.listing_address}</p>
                    <p className="text-sm text-[#d6336c] mt-1">
                      {formatEventDate(b.event_date)}
                    </p>
                    {b.buyer_name && (
                      <p className="text-sm text-[#a0a0a0] mt-2">
                        Renter: <span className="text-white font-semibold">{b.buyer_name}</span>
                      </p>
                    )}
                  </div>
                ))}
                {bookings.length > 3 && (
                  <Link
                    to="/dashboard/bookings"
                    className="block text-center text-[#d6336c] hover:text-[#e8467c] font-semibold py-2"
                  >
                    View all {bookings.length} bookings →
                  </Link>
                )}
              </div>
            )}
          </div>

          {/* Badges Section */}
          <div className="bg-[#111111] border border-[#222222] p-6 mt-6">
            <BadgeDisplay />
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="bg-[#111111] border border-[#222222] p-6">
            <p className="text-[#a0a0a0] mb-4">
              Browse and book parking near events.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link
                to="/dashboard/map"
                className="inline-block px-6 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] transition-colors"
              >
                Find Parking
              </Link>
              <Link
                to="/dashboard/bookings"
                className="inline-block px-6 py-3 bg-transparent text-white border border-[#222222] hover:border-white transition-colors"
              >
                My Bookings
              </Link>
            </div>
          </div>

          {/* Badges Section */}
          <div className="bg-[#111111] border border-[#222222] p-6">
            <BadgeDisplay />
          </div>
        </div>
      )}
    </div>
  )
}
