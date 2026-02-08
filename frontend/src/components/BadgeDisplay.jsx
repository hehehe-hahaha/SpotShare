import { useState, useEffect } from 'react'
import { api } from '../services/api'

export default function BadgeDisplay({ userId = null }) {
  const [badges, setBadges] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchBadges()
  }, [userId])

  const fetchBadges = async () => {
    setLoading(true)
    try {
      const endpoint = userId ? `/badges/user/${userId}` : '/badges/me'
      const { data } = await api.get(endpoint)
      setBadges(data)
    } catch (err) {
      console.error('Failed to fetch badges:', err)
      setBadges([])
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="text-sm text-gray-500">Loading badges...</div>
    )
  }

  if (badges.length === 0) {
    return (
      <div className="text-sm text-gray-500 italic">
        No badges earned yet. Keep using SpotShare to unlock achievements!
      </div>
    )
  }

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-semibold text-gray-900">🏆 Achievements</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
        {badges.map((badge) => (
          <div
            key={badge.id}
            className="bg-gradient-to-br from-yellow-50 to-orange-50 border-2 border-yellow-300 rounded-lg p-3 hover:shadow-md transition-shadow"
            title={`Earned on ${new Date(badge.earned_at).toLocaleDateString()}`}
          >
            <div className="flex items-start gap-2">
              <div className="text-3xl">{badge.badge_icon}</div>
              <div className="flex-1">
                <h4 className="font-semibold text-gray-900 text-sm">
                  {badge.badge_name}
                </h4>
                <p className="text-xs text-gray-600 mt-0.5">
                  {badge.badge_description}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {new Date(badge.earned_at).toLocaleDateString()}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
