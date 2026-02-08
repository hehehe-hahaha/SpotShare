import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import { api } from '../services/api'

const defaultAmenities = { covered: false, ev: false, security: false }

export default function LeaserListingsPage() {
  const { user } = useAuth()
  const [listings, setListings] = useState([])
  const [loading, setLoading] = useState(true)
  const [formOpen, setFormOpen] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [form, setForm] = useState({
    address: '',
    suggested_price: '',
    availability: [{ start: '', end: '' }],
    amenities: { ...defaultAmenities },
  })
  const [submitError, setSubmitError] = useState(null)

  const fetchListings = async () => {
    try {
      const { data } = await api.get('/listings/me')
      setListings(data)
    } catch {
      setListings([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (user?.role === 'leaser') {
      fetchListings()
    }
  }, [user?.role])

  const resetForm = () => {
    setForm({
      address: '',
      suggested_price: '',
      availability: [{ start: '', end: '' }],
      amenities: { ...defaultAmenities },
    })
    setFormOpen(false)
    setEditingId(null)
    setSubmitError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitError(null)
    
    console.log('Form availability before filtering:', form.availability)
    
    const availability = form.availability
      .filter((a) => a.start && a.end)
      .map((a) => ({ start: a.start, end: a.end }))
    
    console.log('Filtered availability:', availability)
    
    const payload = {
      address: form.address.trim(),
      suggested_price: parseFloat(form.suggested_price) || 0,
      availability: availability.length ? availability : [],
      amenities: form.amenities || { covered: false, ev: false, security: false },
    }

    console.log('Final payload being sent:', JSON.stringify(payload, null, 2))

    try {
      if (editingId) {
        const response = await api.put(`/listings/${editingId}`, payload)
        console.log('Update response:', response.data)
      } else {
        const response = await api.post('/listings', payload)
        console.log('Create response:', response.data)
      }
      resetForm()
      fetchListings()
    } catch (err) {
      console.error('Submit error:', err.response?.data || err)
      const detail = err.response?.data?.detail
      let msg = 'Failed to save listing'
      if (detail) {
        if (typeof detail === 'string') {
          msg = detail
        } else if (Array.isArray(detail)) {
          msg = detail.map((d) => d.msg || JSON.stringify(d)).join(', ')
        }
      } else if (err.message) {
        msg = err.message
      }
      setSubmitError(msg)
    }
  }

  const handleEdit = (listing) => {
    console.log('Editing listing:', listing)
    console.log('Listing availability:', listing.availability)
    
    const formData = {
      address: listing.address,
      suggested_price: String(listing.suggested_price),
      availability:
        listing.availability?.length > 0
          ? listing.availability.map((a) => ({
              start: a.start || '',
              end: a.end || '',
            }))
          : [{ start: '', end: '' }],
      amenities: { ...defaultAmenities, ...listing.amenities },
    }
    
    console.log('Setting form to:', formData)
    setForm(formData)
    setEditingId(listing.id)
    setFormOpen(true)
  }

  const handleDeactivate = async (id) => {
    if (!confirm('Deactivate this listing?')) return
    try {
      await api.delete(`/listings/${id}`)
      fetchListings()
    } catch {
      setSubmitError('Failed to deactivate')
    }
  }

  const addAvailabilityRange = () => {
    setForm((f) => ({
      ...f,
      availability: [...f.availability, { start: '', end: '' }],
    }))
  }

  if (user?.role !== 'leaser') {
    return (
      <div className="text-[#a0a0a0]">
        This page is only available for leasers.
      </div>
    )
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-white">My Listings</h1>
        <button
          onClick={() => {
            resetForm()
            setFormOpen(!formOpen)
          }}
          className="px-4 py-2 bg-[#d6336c] text-white hover:bg-[#e8467c] transition-colors"
        >
          {formOpen ? 'Cancel' : 'Add Listing'}
        </button>
      </div>

      {formOpen && (
        <form
          onSubmit={handleSubmit}
          className="mb-8 p-6 bg-[#111111] border border-[#222222]"
        >
          <h2 className="text-lg font-semibold text-white mb-4">
            {editingId ? 'Edit Listing' : 'Add New Listing'}
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-white mb-1">
                Address
              </label>
              <input
                type="text"
                value={form.address}
                onChange={(e) => setForm((f) => ({ ...f, address: e.target.value }))}
                placeholder="123 Main St, City, State"
                className="w-full px-3 py-2 bg-white border border-[#222222] text-black placeholder-gray-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-white mb-1">
                Suggested Price ($)
              </label>
              <input
                type="number"
                min="0"
                step="0.01"
                value={form.suggested_price}
                onChange={(e) =>
                  setForm((f) => ({ ...f, suggested_price: e.target.value }))
                }
                className="w-full px-3 py-2 bg-white border border-[#222222] text-black"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-white mb-2">
                Amenities
              </label>
              <div className="flex gap-6">
                <label className="flex items-center gap-2 text-white">
                  <input
                    type="checkbox"
                    checked={form.amenities.covered}
                    onChange={(e) =>
                      setForm((f) => ({
                        ...f,
                        amenities: { ...f.amenities, covered: e.target.checked },
                      }))
                    }
                    className="accent-[#d6336c]"
                  />
                  <span>Covered</span>
                </label>
                <label className="flex items-center gap-2 text-white">
                  <input
                    type="checkbox"
                    checked={form.amenities.ev}
                    onChange={(e) =>
                      setForm((f) => ({
                        ...f,
                        amenities: { ...f.amenities, ev: e.target.checked },
                      }))
                    }
                    className="accent-[#d6336c]"
                  />
                  <span>EV Charging</span>
                </label>
                <label className="flex items-center gap-2 text-white">
                  <input
                    type="checkbox"
                    checked={form.amenities.security}
                    onChange={(e) =>
                      setForm((f) => ({
                        ...f,
                        amenities: { ...f.amenities, security: e.target.checked },
                      }))
                    }
                    className="accent-[#d6336c]"
                  />
                  <span>Security</span>
                </label>
              </div>
            </div>
            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="block text-sm font-medium text-white">
                  Availability (date ranges)
                </label>
                <button
                  type="button"
                  onClick={addAvailabilityRange}
                  className="text-sm text-[#d6336c] hover:text-[#e8467c]"
                >
                  + Add range
                </button>
              </div>
              <div className="space-y-2">
                {form.availability.map((a, i) => (
                  <div key={i} className="flex gap-2 items-center">
                    <input
                      type="date"
                      value={a.start || ''}
                      onChange={(e) => {
                        console.log(`Date start [${i}] changed to:`, e.target.value)
                        const next = [...form.availability]
                        next[i] = { ...next[i], start: e.target.value }
                        setForm((f) => ({ ...f, availability: next }))
                        console.log('Updated form.availability:', next)
                      }}
                      className="px-3 py-2 bg-white border border-[#222222] text-black"
                      placeholder="YYYY-MM-DD"
                    />
                    <span className="text-[#a0a0a0]">to</span>
                    <input
                      type="date"
                      value={a.end || ''}
                      onChange={(e) => {
                        console.log(`Date end [${i}] changed to:`, e.target.value)
                        const next = [...form.availability]
                        next[i] = { ...next[i], end: e.target.value }
                        setForm((f) => ({ ...f, availability: next }))
                        console.log('Updated form.availability:', next)
                      }}
                      className="px-3 py-2 bg-white border border-[#222222] text-black"
                      placeholder="YYYY-MM-DD"
                    />
                  </div>
                ))}
              </div>
            </div>
          </div>
          {submitError && (
            <p className="mt-2 text-sm text-red-400">{submitError}</p>
          )}
          <div className="mt-4 flex gap-2">
            <button
              type="submit"
              className="px-4 py-2 bg-[#d6336c] text-white hover:bg-[#e8467c] transition-colors"
            >
              {editingId ? 'Update' : 'Create'} Listing
            </button>
            <button
              type="button"
              onClick={resetForm}
              className="px-4 py-2 bg-transparent border border-[#222222] text-white hover:border-white transition-colors"
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      {loading ? (
        <div className="text-[#a0a0a0]">Loading listings...</div>
      ) : listings.length === 0 ? (
        <div className="p-8 bg-[#111111] border border-[#222222] text-center text-[#a0a0a0]">
          No listings yet. Click "Add Listing" to create your first spot.
        </div>
      ) : (
        <div className="space-y-4">
          {listings.map((listing) => (
            <div
              key={listing.id}
              className={`p-4 border ${
                listing.is_active ? 'bg-[#111111] border-[#222222]' : 'bg-[#0a0a0a] border-[#222222] opacity-60'
              }`}
            >
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-semibold text-white">{listing.address}</h3>
                  <p className="text-sm text-[#a0a0a0]">
                    ${listing.suggested_price}/day
                    {listing.lat && listing.lng && (
                      <span> • {listing.lat.toFixed(4)}, {listing.lng.toFixed(4)}</span>
                    )}
                  </p>
                  <div className="flex gap-2 mt-1 text-xs">
                    {listing.amenities?.covered && (
                      <span className="px-2 py-0.5 bg-[#d6336c]/20 text-[#d6336c]">Covered</span>
                    )}
                    {listing.amenities?.ev && (
                      <span className="px-2 py-0.5 bg-green-500/20 text-green-400">EV</span>
                    )}
                    {listing.amenities?.security && (
                      <span className="px-2 py-0.5 bg-blue-500/20 text-blue-400">Security</span>
                    )}
                  </div>
                  {listing.availability && listing.availability.length > 0 && (
                    <p className="text-xs text-[#a0a0a0] mt-1">
                      Available: {listing.availability.map((a, i) => (
                        <span key={i}>
                          {i > 0 && ', '}
                          {a.start} to {a.end}
                        </span>
                      ))}
                    </p>
                  )}
                  {listing.active_events?.length > 0 && (
                    <p className="text-xs text-green-400 mt-1">
                      Active for {listing.active_events.length} event(s)
                    </p>
                  )}
                  {!listing.is_active && (
                    <span className="text-amber-400 text-sm font-medium">Inactive</span>
                  )}
                </div>
                <div className="flex gap-2">
                  {listing.is_active && (
                    <button
                      onClick={() => handleEdit(listing)}
                      className="px-3 py-1 text-sm bg-[#d6336c]/20 text-[#d6336c] hover:bg-[#d6336c]/30 transition-colors"
                    >
                      Edit
                    </button>
                  )}
                  {listing.is_active && (
                    <button
                      onClick={() => handleDeactivate(listing.id)}
                      className="px-3 py-1 text-sm bg-red-500/20 text-red-400 hover:bg-red-500/30 transition-colors"
                    >
                      Deactivate
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
