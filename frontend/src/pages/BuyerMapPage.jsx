import { useState, useEffect, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet'
import L from 'leaflet'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'
import PaymentCheckoutModal from '../components/PaymentCheckoutModal'

import 'leaflet/dist/leaflet.css'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

// Custom venue icon - bigger, pink, music note
const venueIcon = L.divIcon({
  className: 'custom-venue-icon',
  html: `
    <div style="
      position: relative;
      width: 48px;
      height: 48px;
      display: flex;
      align-items: center;
      justify-content: center;
    ">
      <div style="
        position: absolute;
        width: 48px;
        height: 48px;
        background: #d6336c;
        border-radius: 50% 50% 50% 0;
        transform: rotate(-45deg);
        border: 3px solid white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
      "></div>
      <div style="
        position: relative;
        font-size: 24px;
        z-index: 10;
        transform: translateY(-2px);
      ">🎵</div>
    </div>
  `,
  iconSize: [48, 48],
  iconAnchor: [24, 48],
  popupAnchor: [0, -48],
})

function MapCenter({ center, zoom }) {
  const map = useMap()
  useEffect(() => {
    if (center) map.setView(center, zoom)
  }, [center, zoom, map])
  return null
}

function StarRating({ rating }) {
  const full = Math.floor(rating)
  const hasHalf = rating % 1 >= 0.5
  const empty = 5 - full - (hasHalf ? 1 : 0)
  return (
    <span className="inline-flex text-amber-500 text-sm">
      {'★'.repeat(full)}
      {hasHalf && '½'}
      {'☆'.repeat(empty)}
    </span>
  )
}

export default function BuyerMapPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [events, setEvents] = useState([])
  const [bookingLoading, setBookingLoading] = useState(false)
  const [selectedEventId, setSelectedEventId] = useState(null)
  const [listings, setListings] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    max_distance: '',
    max_price: '',
    amenities: { covered: false, ev: false, security: false },
    sort_by: 'distance',
  })
  const [appliedFilters, setAppliedFilters] = useState(filters)
  const [selectedListing, setSelectedListing] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [loadingRecommendations, setLoadingRecommendations] = useState(false)
  const [showPaymentModal, setShowPaymentModal] = useState(false)
  const [pendingBookingListing, setPendingBookingListing] = useState(null)
  const [walkingRoute, setWalkingRoute] = useState(null)
  const [routeInfo, setRouteInfo] = useState(null)
  const [loadingRoute, setLoadingRoute] = useState(false)

  const applyFilters = () => setAppliedFilters(filters)

  const fetchWalkingRoute = async (listing) => {
    if (!selectedEvent?.lat || !selectedEvent?.lng || !listing?.lat || !listing?.lng) {
      return
    }
    
    setLoadingRoute(true)
    try {
      // Using OSRM (Open Source Routing Machine) - completely free, no API key needed
      // This provides actual walking paths following roads and sidewalks
      const response = await fetch(
        `https://router.project-osrm.org/route/v1/foot/${selectedEvent.lng},${selectedEvent.lat};${listing.lng},${listing.lat}?overview=full&geometries=geojson`
      )
      
      if (response.ok) {
        const data = await response.json()
        
        if (data.routes && data.routes.length > 0) {
          const route = data.routes[0]
          const coordinates = route.geometry.coordinates
          
          // Convert from [lng, lat] to [lat, lng] for Leaflet
          const routePoints = coordinates.map(coord => [coord[1], coord[0]])
          
          const distanceMeters = route.distance // in meters
          const distanceMiles = distanceMeters / 1609.34
          
          // Calculate realistic walking time based on average walking speed of 3 mph
          // This is more accurate than OSRM's foot profile which can be optimistic
          const walkingSpeedMph = 3.0 // average walking speed
          const durationMinutes = Math.ceil((distanceMiles / walkingSpeedMph) * 60)
          
          console.log('Route details:', {
            distanceMeters,
            distanceMiles: distanceMiles.toFixed(2),
            osrmDuration: route.duration,
            calculatedDuration: durationMinutes
          })
          
          setWalkingRoute(routePoints)
          setRouteInfo({
            duration: durationMinutes,
            distance: distanceMiles.toFixed(2),
          })
        } else {
          throw new Error('No route found')
        }
      } else {
        throw new Error('Route API failed')
      }
    } catch (error) {
      console.log('Route fetch failed:', error.message)
      // Fallback: calculate based on straight-line distance
      const distance = listing.walking_distance_miles || 0
      const duration = distance > 0 ? Math.ceil((distance / 3.0) * 60) : null
      
      setWalkingRoute([
        [selectedEvent.lat, selectedEvent.lng],
        [listing.lat, listing.lng]
      ])
      setRouteInfo({
        duration: duration,
        distance: distance?.toFixed(2) || null,
      })
    } finally {
      setLoadingRoute(false)
    }
  }

  const handleListingClick = (listing) => {
    setSelectedListing(listing)
    fetchWalkingRoute(listing)
  }

  const clearSelection = () => {
    setSelectedListing(null)
    setWalkingRoute(null)
    setRouteInfo(null)
  }

  const handleBook = (listingOverride) => {
    const listing = listingOverride || selectedListing
    if (!listing || !selectedEventId) return
    setPendingBookingListing(listing)
    setShowPaymentModal(true)
  }

  const handlePaymentComplete = async () => {
    if (!pendingBookingListing || !selectedEventId) return
    setShowPaymentModal(false)
    setBookingLoading(true)
    try {
      const { data } = await api.post('/bookings', {
        listing_id: pendingBookingListing.id,
        event_id: selectedEventId,
      })
      navigate('/dashboard/bookings', { state: { bookingId: data.id } })
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to book')
    } finally {
      setBookingLoading(false)
      setPendingBookingListing(null)
    }
  }

  const fetchEvents = async () => {
    try {
      const { data } = await api.get('/events?include_past=true')
      setEvents(data)
      if (data.length > 0 && !selectedEventId) {
        setSelectedEventId(data[0].id)
      }
    } catch {
      setEvents([])
    }
  }

  const fetchListings = async () => {
    if (!selectedEventId) {
      setListings([])
      setLoading(false)
      return
    }
    setLoading(true)
    try {
      const params = new URLSearchParams()
      params.set('event_id', selectedEventId)
      params.set('sort_by', appliedFilters.sort_by)
      if (appliedFilters.max_distance) params.set('max_distance', appliedFilters.max_distance)
      if (appliedFilters.max_price) params.set('max_price', appliedFilters.max_price)
      const amenityList = Object.entries(appliedFilters.amenities)
        .filter(([, v]) => v)
        .map(([k]) => k)
      if (amenityList.length) params.set('amenities', amenityList.join(','))

      const { data } = await api.get(`/listings?${params}`)
      setListings(data)
    } catch {
      setListings([])
    } finally {
      setLoading(false)
    }
  }

  const fetchRecommendations = async () => {
    if (!selectedEventId) {
      setRecommendations([])
      return
    }
    setLoadingRecommendations(true)
    try {
      const { data } = await api.get(`/listings/recommendations/${selectedEventId}?limit=3`)
      setRecommendations(data)
    } catch {
      setRecommendations([])
    } finally {
      setLoadingRecommendations(false)
    }
  }

  useEffect(() => {
    fetchEvents()
  }, [])

  useEffect(() => {
    fetchListings()
    fetchRecommendations()
  }, [selectedEventId, appliedFilters])

  const selectedEvent = useMemo(
    () => events.find((e) => e.id === selectedEventId),
    [events, selectedEventId],
  )

  const mapCenter = useMemo(() => {
    if (selectedListing?.lat && selectedListing?.lng) {
      return [selectedListing.lat, selectedListing.lng]
    }
    if (listings.length > 0 && listings[0].lat && listings[0].lng) {
      return [listings[0].lat, listings[0].lng]
    }
    if (selectedEvent?.lat && selectedEvent?.lng) {
      return [selectedEvent.lat, selectedEvent.lng]
    }
    return [37.7749, -122.4194]
  }, [selectedListing, listings, selectedEvent])

  const mapZoom = selectedListing?.lat ? 16 : 14

  if (user?.role !== 'buyer') {
    return (
      <div className="text-gray-600">
        This page is only available for buyers.
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-bold text-white mb-2">
        Find Parking
      </h1>

      {/* AI Recommendations Section */}
      {recommendations.length > 0 && (
        <div className="bg-[#111111] border border-[#222222] p-5">
          <div className="flex items-center gap-2 mb-4">
            <h2 className="text-lg font-bold text-white">Recommended for You</h2>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {recommendations.map((rec) => (
              <div
                key={rec.id}
                className="bg-[#0a0a0a] border border-[#222222] p-4 hover:border-[#d6336c] transition-all cursor-pointer"
                onClick={() => {
                  handleListingClick(rec)
                }}
              >
                <p className="text-sm font-semibold text-white truncate">{rec.address}</p>
                <div className="flex items-center justify-between mt-2">
                  <span className="text-lg font-bold text-white">${rec.suggested_price}</span>
                  <span className="text-xs text-[#666666]">{rec.walking_distance_miles} mi</span>
                </div>
                <div className="flex items-center gap-1 mt-1">
                  <StarRating rating={rec.leaser_rating_avg} />
                  <span className="text-xs text-[#666666]">({rec.leaser_rating_count})</span>
                </div>
                <div className="flex gap-1 mt-2">
                  {rec.amenities?.covered && (
                    <span className="text-xs px-2 py-0.5 bg-[#d6336c]/20 text-[#d6336c]">Covered</span>
                  )}
                  {rec.amenities?.ev && (
                    <span className="text-xs px-2 py-0.5 bg-green-500/20 text-green-400">EV</span>
                  )}
                  {rec.amenities?.security && (
                    <span className="text-xs px-2 py-0.5 bg-blue-500/20 text-blue-400">Security</span>
                  )}
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    handleBook(rec)
                  }}
                  disabled={bookingLoading}
                  className="w-full mt-3 px-3 py-2 bg-[#d6336c] text-white text-sm font-semibold hover:bg-[#e8467c] disabled:bg-[#333333] transition-colors"
                >
                  Book Now
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="flex flex-col lg:flex-row gap-4">
        <div className="lg:w-72 shrink-0 space-y-4 flex flex-col">
          <div className="bg-[#111111] border border-[#222222] p-4">
            <label className="block text-sm font-bold text-white mb-2">
              Select Event
            </label>
            <select
              value={selectedEventId ?? ''}
              onChange={(e) => setSelectedEventId(Number(e.target.value))}
              className="w-full px-3 py-2 bg-black border border-[#222222] text-white focus:border-[#d6336c]"
            >
              {events.length === 0 ? (
                <option value="">No events</option>
              ) : (
                events.map((e) => (
                  <option key={e.id} value={e.id}>
                    {e.name} — {new Date(e.date).toLocaleDateString()}
                  </option>
                ))
              )}
            </select>
          </div>

          <div className="bg-[#111111] border border-[#222222] p-4 space-y-4">
            <h3 className="font-bold text-white">
              Filters
            </h3>
            <div>
              <label className="block text-sm text-[#a0a0a0] mb-1">
                Max distance (mi)
              </label>
              <input
                type="number"
                min="0"
                step="0.1"
                value={filters.max_distance}
                onChange={(e) =>
                  setFilters((f) => ({ ...f, max_distance: e.target.value }))
                }
                placeholder="Any"
                className="w-full px-3 py-2 bg-black border border-[#222222] text-white focus:border-[#d6336c]"
              />
            </div>
            <div>
              <label className="block text-sm text-[#a0a0a0] mb-1">
                Max price ($)
              </label>
              <input
                type="number"
                min="0"
                step="1"
                value={filters.max_price}
                onChange={(e) =>
                  setFilters((f) => ({ ...f, max_price: e.target.value }))
                }
                placeholder="Any"
                className="w-full px-3 py-2 bg-black border border-[#222222] text-white focus:border-[#d6336c]"
              />
            </div>
            <div>
              <label className="block text-sm text-[#a0a0a0] mb-2">Amenities</label>
              <div className="space-y-2">
                {['covered', 'ev', 'security'].map((key) => (
                  <label key={key} className="flex items-center gap-2 text-white">
                    <input
                      type="checkbox"
                      checked={filters.amenities[key]}
                      onChange={(e) =>
                        setFilters((f) => ({
                          ...f,
                          amenities: {
                            ...f.amenities,
                            [key]: e.target.checked,
                          },
                        }))
                      }
                      className="accent-[#d6336c]"
                    />
                    <span className="capitalize text-sm">{key}</span>
                  </label>
                ))}
              </div>
            </div>
            <div>
              <label className="block text-sm text-[#a0a0a0] mb-1">Sort by</label>
              <select
                value={filters.sort_by}
                onChange={(e) =>
                  setFilters((f) => ({ ...f, sort_by: e.target.value }))
                }
                className="w-full px-3 py-2 bg-black border border-[#222222] text-white focus:border-[#d6336c]"
              >
                <option value="distance">Distance</option>
                <option value="price">Price</option>
                <option value="rating">Rating</option>
              </select>
            </div>
            <button
              onClick={applyFilters}
              className="w-full px-4 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] transition-colors"
            >
              Apply Filters
            </button>
          </div>

          {selectedListing && (
            <div className="bg-[#111111] border border-[#d6336c] p-4 lg:block">
              <h3 className="font-bold text-white mb-2">
                Selected Spot
              </h3>
              <p className="text-2xl font-bold text-[#d6336c]">
                ${selectedListing.suggested_price}
              </p>
              <p className="text-sm text-[#a0a0a0] mt-1">{selectedListing.address}</p>
              {loadingRoute && (
                <p className="text-sm text-[#a0a0a0] mt-2 flex items-center gap-1">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Loading route...
                </p>
              )}
              {routeInfo && routeInfo.duration && (
                <div className="mt-3 p-3 bg-green-500/10 border border-green-500/30">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-xs text-green-400">Walking Route</p>
                      <p className="text-lg font-bold text-green-400">
                        {routeInfo.duration} min
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-xs text-green-400">Distance</p>
                      <p className="text-lg font-bold text-green-400">
                        {routeInfo.distance} mi
                      </p>
                    </div>
                  </div>
                </div>
              )}
              {!routeInfo && !loadingRoute && selectedListing.walking_distance_miles != null && (
                <p className="text-sm text-[#a0a0a0] mt-1">
                  {selectedListing.walking_distance_miles} mi walk
                </p>
              )}
              <div className="flex flex-wrap gap-1 mt-2 text-xs">
                {selectedListing.amenities?.covered && (
                  <span className="px-2 py-1 bg-[#d6336c]/20 text-[#d6336c]">Covered</span>
                )}
                {selectedListing.amenities?.ev && (
                  <span className="px-2 py-1 bg-green-500/20 text-green-400">EV</span>
                )}
                {selectedListing.amenities?.security && (
                  <span className="px-2 py-1 bg-blue-500/20 text-blue-400">Security</span>
                )}
              </div>
              {selectedListing.leaser_rating_count > 0 && (
                <div className="mt-2">
                  <StarRating rating={selectedListing.leaser_rating_avg} />
                  <span className="text-xs text-[#666666] ml-1">
                    ({selectedListing.leaser_rating_count})
                  </span>
                </div>
              )}
              <button
                className="mt-3 w-full px-4 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] disabled:opacity-50 transition-colors"
                onClick={handleBook}
                disabled={bookingLoading}
              >
                {bookingLoading ? 'Booking...' : 'Book Spot'}
              </button>
              <button
                className="mt-2 w-full px-3 py-1 text-sm text-[#666666] hover:text-white"
                onClick={clearSelection}
              >
                Clear
              </button>
            </div>
          )}
        </div>

        <div className="flex-1 min-h-[400px] overflow-hidden border border-[#222222] bg-black">
          {loading ? (
            <div className="flex items-center justify-center h-full text-gray-500">
              Loading map...
            </div>
          ) : (
            <MapContainer
              center={mapCenter}
              zoom={mapZoom}
              className="h-full w-full"
              style={{ minHeight: 400 }}
            >
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              />
              <MapCenter center={mapCenter} zoom={mapZoom} />
              {selectedEvent?.lat && selectedEvent?.lng && (
                <Marker
                  position={[selectedEvent.lat, selectedEvent.lng]}
                  icon={venueIcon}
                  eventHandlers={{
                    click: () => clearSelection(),
                  }}
                >
                  <Popup>
                    <div className="min-w-[200px]">
                      <h4 className="font-bold text-red-600 text-lg flex items-center gap-2">
                        🎪 {selectedEvent.name}
                      </h4>
                      <p className="text-sm text-gray-600 mt-2">
                        📍 {selectedEvent.venue_address}
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        📅 {new Date(selectedEvent.date).toLocaleDateString()}
                      </p>
                    </div>
                  </Popup>
                </Marker>
              )}
              {/* Walking route polyline */}
              {walkingRoute && (
                <Polyline
                  positions={walkingRoute}
                  color="#ef4444"
                  weight={4}
                  opacity={0.7}
                  dashArray="10, 10"
                />
              )}
              {listings.map((listing) =>
                listing.lat && listing.lng ? (
                  <Marker
                    key={listing.id}
                    position={[listing.lat, listing.lng]}
                    eventHandlers={{
                      click: () => {
                        handleListingClick(listing)
                      },
                    }}
                  >
                    <Popup>
                      <div className="min-w-[200px]">
                        <h4 className="font-semibold text-gray-900">
                          ${listing.suggested_price}/day
                        </h4>
                        <p className="text-sm text-gray-600 mt-1">
                          {listing.address}
                        </p>
                        {selectedListing?.id === listing.id && loadingRoute && (
                          <p className="text-xs text-orange-600 mt-2 flex items-center gap-1">
                            <svg className="animate-spin h-3 w-3" viewBox="0 0 24 24">
                              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                            </svg>
                            Calculating route...
                          </p>
                        )}
                        {selectedListing?.id === listing.id && !loadingRoute && routeInfo?.duration && (
                          <div className="mt-2 p-2 bg-green-50 border border-green-300 rounded-lg">
                            <p className="text-sm font-bold text-green-700">
                              🚶 {routeInfo.duration} min walk ({routeInfo.distance} mi)
                            </p>
                          </div>
                        )}
                        {(!selectedListing || selectedListing.id !== listing.id) && listing.walking_distance_miles != null && (
                          <p className="text-sm text-indigo-600 mt-1">
                            ~{listing.walking_distance_miles} mi away
                          </p>
                        )}
                        <div className="flex gap-2 mt-2 text-xs">
                          {listing.amenities?.covered && (
                            <span className="px-2 py-0.5 bg-gray-200 rounded">
                              Covered
                            </span>
                          )}
                          {listing.amenities?.ev && (
                            <span className="px-2 py-0.5 bg-gray-200 rounded">
                              EV
                            </span>
                          )}
                          {listing.amenities?.security && (
                            <span className="px-2 py-0.5 bg-gray-200 rounded">
                              Security
                            </span>
                          )}
                        </div>
                        {listing.leaser_rating_count > 0 && (
                          <div className="mt-2">
                            <StarRating rating={listing.leaser_rating_avg} />
                            <span className="text-xs text-gray-500 ml-1">
                              ({listing.leaser_rating_count})
                            </span>
                          </div>
                        )}
                        <button
                          className="mt-3 w-full px-3 py-2 bg-red-500 text-white text-sm font-semibold rounded-lg hover:bg-red-600 disabled:opacity-50 transition-colors"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleBook(listing)
                          }}
                        >
                          {bookingLoading ? 'Booking...' : '🎫 Book'}
                        </button>
                      </div>
                    </Popup>
                  </Marker>
                ) : null,
              )}
            </MapContainer>
          )}
        </div>
      </div>

      {selectedListing && (
        <div className="bg-[#111111] border border-[#d6336c] p-4 mt-4 lg:hidden">
          <h3 className="font-bold text-white mb-2">
            Selected Spot
          </h3>
          <p className="text-2xl font-bold text-[#d6336c]">
            ${selectedListing.suggested_price}
          </p>
          <p className="text-sm text-[#a0a0a0] mt-1">{selectedListing.address}</p>
          {loadingRoute && (
            <p className="text-sm text-[#a0a0a0] mt-2 flex items-center gap-1">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Loading route...
            </p>
          )}
          {routeInfo && routeInfo.duration && (
            <div className="mt-3 p-3 bg-green-500/10 border border-green-500/30">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs text-green-400">Walking Route</p>
                  <p className="text-lg font-bold text-green-400">
                    {routeInfo.duration} min
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-green-400">Distance</p>
                  <p className="text-lg font-bold text-green-400">
                    {routeInfo.distance} mi
                  </p>
                </div>
              </div>
            </div>
          )}
          {!routeInfo && !loadingRoute && selectedListing.walking_distance_miles != null && (
            <p className="text-sm text-[#a0a0a0] mt-1">
              {selectedListing.walking_distance_miles} mi walk
            </p>
          )}
          <div className="flex gap-1 mt-2 text-xs">
            {selectedListing.amenities?.covered && (
              <span className="px-2 py-1 bg-[#d6336c]/20 text-[#d6336c]">Covered</span>
            )}
            {selectedListing.amenities?.ev && (
              <span className="px-2 py-1 bg-green-500/20 text-green-400">EV</span>
            )}
            {selectedListing.amenities?.security && (
              <span className="px-2 py-1 bg-blue-500/20 text-blue-400">Security</span>
            )}
          </div>
          {selectedListing.leaser_rating_count > 0 && (
            <div className="mt-2">
              <StarRating rating={selectedListing.leaser_rating_avg} />
              <span className="text-xs text-[#666666] ml-1">
                ({selectedListing.leaser_rating_count})
              </span>
            </div>
          )}
          <button
            className="mt-3 w-full px-4 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] disabled:opacity-50 transition-colors"
            onClick={handleBook}
            disabled={bookingLoading}
          >
            {bookingLoading ? 'Booking...' : 'Book Spot'}
          </button>
        </div>
      )}

      {/* Payment Modal */}
      {showPaymentModal && pendingBookingListing && (
        <PaymentCheckoutModal
          listing={pendingBookingListing}
          event={selectedEvent}
          onClose={() => {
            setShowPaymentModal(false)
            setPendingBookingListing(null)
          }}
          onPaymentComplete={handlePaymentComplete}
        />
      )}
    </div>
  )
}
