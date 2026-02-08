import { useState, useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import RatingModal from '../components/RatingModal'
import { StarRating } from '../components/RatingModal'

function formatEventDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

export default function MyBookingsPage() {
  const { user } = useAuth()
  const location = useLocation()
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const confirmedBookingId = location.state?.bookingId
  const [ratingModalBooking, setRatingModalBooking] = useState(null)
  const [givenRatings, setGivenRatings] = useState(new Set())
  const [receivedRatings, setReceivedRatings] = useState({})

  const fetchBookings = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/bookings/me')
      setBookings(data)
    } catch {
      setBookings([])
    } finally {
      setLoading(false)
    }
  }

  const fetchRatings = async () => {
    try {
      const { data: given } = await api.get('/ratings/me/given')
      const ratedBookingIds = new Set(given.map((r) => r.booking_id))
      setGivenRatings(ratedBookingIds)

      const { data: received } = await api.get('/ratings/me/received')
      const receivedByBooking = {}
      received.forEach((r) => {
        receivedByBooking[r.booking_id] = r
      })
      setReceivedRatings(receivedByBooking)
    } catch (err) {
      console.error('Failed to fetch ratings', err)
    }
  }

  useEffect(() => {
    fetchBookings()
    fetchRatings()
  }, [])

  const isLeaser = user?.role === 'leaser'
  const confirmedBooking = confirmedBookingId
    ? bookings.find((b) => b.id === confirmedBookingId)
    : null

  const handleRatingSuccess = () => {
    fetchRatings()
  }

  const isPastEvent = (eventDate) => {
    if (!eventDate) return false
    return new Date(eventDate) < new Date()
  }

  if (!user?.role) {
    return null
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">
          {isLeaser ? 'My Bookings' : 'My Bookings'}
        </h1>
        {!isLeaser && (
          <Link
            to="/dashboard/map"
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            Find Parking
          </Link>
        )}
      </div>

      {confirmedBooking && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <h2 className="text-lg font-semibold text-green-800 mb-2">
            Booking confirmed!
          </h2>
          <p className="text-green-700 text-sm mb-2">
            Your spot is reserved for {confirmedBooking.event_name}.
          </p>
          <div className="text-sm text-green-800 space-y-1">
            <p><strong>Address:</strong> {confirmedBooking.listing_address}</p>
            <p><strong>Leaser:</strong> {confirmedBooking.leaser_name}</p>
            <p><strong>Event:</strong> {confirmedBooking.event_name} — {formatEventDate(confirmedBooking.event_date)}</p>
            {confirmedBooking.walking_distance_miles != null && (
              <p><strong>Walking distance:</strong> {confirmedBooking.walking_distance_miles} mi</p>
            )}
            <p><strong>Price:</strong> ${confirmedBooking.suggested_price}/day</p>
          </div>
        </div>
      )}

      {loading ? (
        <p className="text-gray-500">Loading bookings...</p>
      ) : bookings.length === 0 ? (
        <div className="bg-white rounded-lg border border-gray-200 p-8 text-center">
          <p className="text-gray-600 mb-4">
            {isLeaser
              ? 'No bookings yet. When buyers book your spots, they will appear here.'
              : 'You have no bookings yet.'}
          </p>
          {!isLeaser && (
            <Link
              to="/dashboard/map"
              className="inline-block px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
            >
              Find Parking
            </Link>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((b) => (
            <div
              key={b.id}
              className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm"
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900">{b.event_name}</h3>
                  <p className="text-sm text-gray-600 mt-1">{b.listing_address}</p>
                  <p className="text-sm text-indigo-600 mt-1">
                    {formatEventDate(b.event_date)}
                  </p>
                  {b.walking_distance_miles != null && (
                    <p className="text-xs text-gray-500 mt-1">
                      {b.walking_distance_miles} mi walk to event
                    </p>
                  )}
                  <div className="flex gap-2 mt-2 text-xs">
                    {b.amenities?.covered && (
                      <span className="px-2 py-0.5 bg-gray-200 rounded">Covered</span>
                    )}
                    {b.amenities?.ev && (
                      <span className="px-2 py-0.5 bg-gray-200 rounded">EV</span>
                    )}
                    {b.amenities?.security && (
                      <span className="px-2 py-0.5 bg-gray-200 rounded">Security</span>
                    )}
                  </div>
                  <p className="text-lg font-medium text-indigo-600 mt-2">
                    ${b.suggested_price}/day
                  </p>
                  {isLeaser && b.buyer_name && (
                    <p className="text-sm text-gray-600 mt-1">
                      Renter: <strong>{b.buyer_name}</strong>
                    </p>
                  )}
                  {!isLeaser && b.leaser_name && (
                    <p className="text-sm text-gray-600 mt-1">
                      Leaser: <strong>{b.leaser_name}</strong>
                    </p>
                  )}

                  {/* Show received rating if exists */}
                  {receivedRatings[b.id] && (
                    <div className="mt-2 p-2 bg-yellow-50 rounded-lg border border-yellow-200">
                      <p className="text-xs text-gray-600 mb-1">
                        {isLeaser ? 'Buyer' : 'Leaser'} rated you:
                      </p>
                      <StarRating rating={receivedRatings[b.id].score} readonly />
                      {receivedRatings[b.id].comment && (
                        <p className="text-xs text-gray-700 mt-1 italic">
                          "{receivedRatings[b.id].comment}"
                        </p>
                      )}
                    </div>
                  )}
                </div>

                {/* Rating button for past events */}
                {isPastEvent(b.event_date) && (
                  <div className="ml-4 flex flex-col gap-2">
                    {givenRatings.has(b.id) ? (
                      <div className="text-center">
                        <div className="text-xs text-green-600 font-medium mb-1">
                          ✓ Rated
                        </div>
                      </div>
                    ) : (
                      <button
                        onClick={() => setRatingModalBooking(b)}
                        className="px-4 py-2 bg-yellow-500 text-white rounded-lg hover:bg-yellow-600 text-sm font-medium"
                      >
                        Rate
                      </button>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Rating Modal */}
      {ratingModalBooking && (
        <RatingModal
          booking={ratingModalBooking}
          onClose={() => setRatingModalBooking(null)}
          onSuccess={handleRatingSuccess}
        />
      )}
    </div>
  )
}
