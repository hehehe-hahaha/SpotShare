import { useState } from 'react'

export default function PaymentCheckoutModal({ listing, event, onClose, onPaymentComplete }) {
  const [cardNumber, setCardNumber] = useState('')
  const [expiry, setExpiry] = useState('')
  const [cvv, setCvv] = useState('')
  const [name, setName] = useState('')
  const [processing, setProcessing] = useState(false)
  const [error, setError] = useState('')

  const price = listing?.suggested_price || 0
  const serviceFee = (price * 0.1).toFixed(2)
  const total = (price + parseFloat(serviceFee)).toFixed(2)

  const formatCardNumber = (value) => {
    const cleaned = value.replace(/\D/g, '')
    const formatted = cleaned.match(/.{1,4}/g)?.join(' ') || cleaned
    return formatted.substring(0, 19) // Max 16 digits + 3 spaces
  }

  const formatExpiry = (value) => {
    const cleaned = value.replace(/\D/g, '')
    if (cleaned.length >= 2) {
      return cleaned.substring(0, 2) + '/' + cleaned.substring(2, 4)
    }
    return cleaned
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    // Basic validation
    if (!cardNumber || !expiry || !cvv || !name) {
      setError('Please fill in all fields')
      return
    }

    const cleanedCard = cardNumber.replace(/\s/g, '')
    if (cleanedCard.length !== 16) {
      setError('Card number must be 16 digits')
      return
    }

    if (cvv.length !== 3) {
      setError('CVV must be 3 digits')
      return
    }

    setProcessing(true)

    // Simulate payment processing (demo mode)
    setTimeout(() => {
      setProcessing(false)
      onPaymentComplete()
    }, 2000)
  }

  return (
    <div className="fixed inset-0 bg-black/90 flex items-center justify-center p-4" style={{ zIndex: 9999 }}>
      <div className="bg-[#111111] border border-[#222222] max-w-md w-full p-6 relative max-h-[90vh] overflow-y-auto">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-[#a0a0a0] hover:text-white text-2xl"
        >
          ×
        </button>

        <div className="mb-6">
          <h2 className="text-2xl font-bold text-white mb-2">
            Checkout
          </h2>
          <p className="text-sm text-[#a0a0a0]">Complete your payment to confirm booking</p>
        </div>

        {/* Demo Mode Banner */}
        <div className="mb-4 bg-yellow-500/10 border border-yellow-500/30 p-3">
          <p className="text-xs text-yellow-500">
            <strong>Demo Mode:</strong> This is a simulated payment gateway. Use any test data (e.g., 4242 4242 4242 4242).
          </p>
        </div>

        {/* Order Summary */}
        <div className="mb-6 p-4 bg-[#0a0a0a] border border-[#222222]">
          <h3 className="font-bold text-white mb-3">Order Summary</h3>
          <div className="space-y-2 text-sm">
            <p className="text-[#a0a0a0]">Event: <strong className="text-white">{event?.name}</strong></p>
            <p className="text-[#a0a0a0]">Location: <span className="text-white">{listing?.address}</span></p>
            <p className="text-[#a0a0a0]">Date: <span className="text-white">{new Date(event?.date).toLocaleDateString()}</span></p>
            <div className="pt-3 mt-3 border-t border-[#222222] space-y-2">
              <div className="flex justify-between">
                <span className="text-[#a0a0a0]">Parking fee:</span>
                <span className="text-white">${price.toFixed(2)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-[#a0a0a0]">Service fee (10%):</span>
                <span className="text-white">${serviceFee}</span>
              </div>
              <div className="flex justify-between text-lg font-bold pt-2 mt-2 border-t border-[#222222]">
                <span className="text-white">Total:</span>
                <span className="text-[#d6336c]">${total}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Payment Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-semibold text-white mb-1">
              Cardholder Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="John Doe"
              className="w-full px-4 py-3 bg-black border border-[#222222] text-white focus:border-[#d6336c] transition-colors"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-white mb-1">
              Card Number
            </label>
            <input
              type="text"
              value={cardNumber}
              onChange={(e) => setCardNumber(formatCardNumber(e.target.value))}
              placeholder="4242 4242 4242 4242"
              className="w-full px-4 py-3 bg-black border border-[#222222] text-white focus:border-[#d6336c] font-mono transition-colors"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-white mb-1">
                Expiry Date
              </label>
              <input
                type="text"
                value={expiry}
                onChange={(e) => setExpiry(formatExpiry(e.target.value))}
                placeholder="MM/YY"
                maxLength={5}
                className="w-full px-4 py-3 bg-black border border-[#222222] text-white focus:border-[#d6336c] font-mono transition-colors"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-white mb-1">
                CVV
              </label>
              <input
                type="text"
                value={cvv}
                onChange={(e) => setCvv(e.target.value.replace(/\D/g, '').substring(0, 3))}
                placeholder="123"
                maxLength={3}
                className="w-full px-4 py-3 bg-black border border-[#222222] text-white focus:border-[#d6336c] font-mono transition-colors"
                required
              />
            </div>
          </div>

          {error && (
            <div className="bg-red-500/10 border border-red-500 text-red-400 px-4 py-3 text-sm">
              {error}
            </div>
          )}

          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 px-6 py-3 border border-[#222222] text-[#a0a0a0] hover:border-white hover:text-white transition-colors"
              disabled={processing}
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={processing}
              className="flex-1 px-6 py-3 bg-[#d6336c] text-white hover:bg-[#e8467c] disabled:bg-[#333333] disabled:cursor-not-allowed font-semibold transition-colors"
            >
              {processing ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Processing...
                </span>
              ) : (
                `Pay $${total}`
              )}
            </button>
          </div>
        </form>

        {/* Security Icons */}
        <div className="mt-6 flex items-center justify-center gap-4 text-xs text-[#666666]">
          <div className="flex items-center gap-1">
            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clipRule="evenodd" />
            </svg>
            Secure Checkout
          </div>
          <span>•</span>
          <span>256-bit SSL</span>
        </div>
      </div>
    </div>
  )
}
