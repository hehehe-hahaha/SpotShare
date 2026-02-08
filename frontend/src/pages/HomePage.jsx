import { Link } from 'react-router-dom'

export default function HomePage() {
  // Mock parking spot data styled as "albums"
  const upcomingSpots = [
    { id: 1, event: 'ACL Festival', address: '2605 Whititis Ave', price: 20, distance: '0.5 mi', image: 'https://images.unsplash.com/photo-1533174072545-7a4b6ad7a6c3?w=400&h=400&fit=crop' },
    { id: 2, event: 'SXSW', address: '1405 E 6th St', price: 35, distance: '0.3 mi', image: 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=400&h=400&fit=crop' },
    { id: 3, event: 'Levitation', address: '711 Red River St', price: 25, distance: '0.8 mi', image: 'https://images.unsplash.com/photo-1493225457124-a3eb161ffa5f?w=400&h=400&fit=crop' },
    { id: 4, event: 'Blues on the Green', address: '2100 Barton Springs Rd', price: 15, distance: '1.2 mi', image: 'https://images.unsplash.com/photo-1506157786151-b8491531f063?w=400&h=400&fit=crop' },
    { id: 5, event: 'Waterloo Records', address: '600 N Lamar Blvd', price: 18, distance: '0.6 mi', image: 'https://images.unsplash.com/photo-1511671782779-c97d3d27a1d4?w=400&h=400&fit=crop' },
    { id: 6, event: 'Stubb\'s BBQ Show', address: '801 Red River St', price: 22, distance: '0.4 mi', image: 'https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?w=400&h=400&fit=crop' },
  ]

  return (
    <div className="-mx-4 sm:-mx-6 lg:-mx-8 -my-8">
      {/* Hero Banner */}
      <section className="relative bg-[#0a0a0a] border-b border-[#222222]">
        <div className="relative h-[300px] md:h-[400px] overflow-hidden">
          {/* Background image with overlay */}
          <div 
            className="absolute inset-0 bg-cover bg-center"
            style={{
              backgroundImage: 'url(https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=1200&h=400&fit=crop)',
            }}
          >
            <div className="absolute inset-0 bg-gradient-to-t from-black via-black/70 to-black/30"></div>
          </div>
          
          {/* Hero Content */}
          <div className="relative h-full flex flex-col items-center justify-center px-4 text-center">
            <h1 className="text-5xl md:text-7xl font-bold mb-4 tracking-tight">
              <span className="text-white">SPOT</span>
              <span className="text-[#d6336c]">SHARE</span>
            </h1>
            <p className="text-xl md:text-2xl text-gray-300 mb-8 max-w-2xl">
              Premium parking for Austin's live music venues
            </p>
            <div className="flex gap-4">
              <Link
                to="/login"
                className="px-8 py-3 bg-[#d6336c] text-white font-semibold hover:bg-[#e8467c] transition-all"
              >
                Get Started
              </Link>
              <Link
                to="/role-select"
                className="px-8 py-3 bg-transparent text-white font-semibold border border-white hover:bg-white hover:text-black transition-all"
              >
                List Your Spot
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Upcoming Events Section - Album Grid Style */}
      <section className="bg-black px-4 py-16">
        <div className="max-w-7xl mx-auto">
          <div className="flex items-baseline justify-between mb-8">
            <h2 className="text-3xl md:text-4xl font-bold text-white">
              Available Events
            </h2>
            <Link to="/dashboard/map" className="text-[#a0a0a0] hover:text-white text-sm font-medium">
              View More
            </Link>
          </div>

          {/* Album Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4 md:gap-6">
            {upcomingSpots.map((spot) => (
              <div key={spot.id} className="vinyl-card group">
                {/* Album Art */}
                <div className="vinyl-card-image aspect-square">
                  <img 
                    src={spot.image} 
                    alt={spot.event}
                    className="w-full h-full object-cover"
                  />
                  {/* Hover Overlay */}
                  <div className="vinyl-card-overlay">
                    <Link
                      to="/login"
                      className="px-6 py-2 bg-white text-black font-semibold hover:bg-gray-200 transition-colors"
                    >
                      View
                    </Link>
                  </div>
                </div>
                
                {/* Info */}
                <div className="p-3">
                  <h3 className="font-bold text-white text-sm mb-1 truncate">
                    {spot.event}
                  </h3>
                  <p className="text-[#a0a0a0] text-xs mb-2 truncate">
                    {spot.address}
                  </p>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-white font-semibold">${spot.price}</span>
                    <span className="text-[#666666]">{spot.distance}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="bg-[#0a0a0a] px-4 py-16 border-t border-[#222222]">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-white mb-12 text-center">
            Why SpotShare
          </h2>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-12 h-12 bg-[#d6336c]/20 mx-auto mb-4 flex items-center justify-center">
                <span className="text-2xl">🅿️</span>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                Hassle-Free Parking
              </h3>
              <p className="text-[#a0a0a0] leading-relaxed">
                Reserve your spot in advance and skip the stress
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-12 h-12 bg-[#d6336c]/20 mx-auto mb-4 flex items-center justify-center">
                <span className="text-2xl">💰</span>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                Affordable Pricing
              </h3>
              <p className="text-[#a0a0a0] leading-relaxed">
                Competitive rates that fit your budget
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-12 h-12 bg-[#d6336c]/20 mx-auto mb-4 flex items-center justify-center">
                <span className="text-2xl">📍</span>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                Proximity to the Venue
              </h3>
              <p className="text-[#a0a0a0] leading-relaxed">
                Walk to the show in minutes, not miles
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative bg-[#111111] px-4 py-20 border-t border-[#222222]">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-6">
            Join SpotShare
          </h2>
          <p className="text-xl text-[#a0a0a0] mb-8">
            Never worry about festival parking again
          </p>
          <Link
            to="/login"
            className="inline-block px-10 py-4 bg-[#d6336c] text-white font-semibold text-lg hover:bg-[#e8467c] transition-colors"
          >
            Get Started
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-black border-t border-[#222222] px-4 py-12">
        <div className="max-w-6xl mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-center gap-6">
            <div className="flex items-center gap-2">
              <span className="text-2xl font-bold text-white">SPOTSHARE</span>
            </div>
            <div className="flex gap-8 text-sm text-[#a0a0a0]">
              <a href="#" className="hover:text-white transition-colors">About</a>
              <a href="#" className="hover:text-white transition-colors">Terms</a>
              <a href="#" className="hover:text-white transition-colors">Privacy</a>
              <a href="#" className="hover:text-white transition-colors">Contact</a>
            </div>
          </div>
          <div className="mt-8 text-center text-xs text-[#666666]">
            © 2026 SpotShare. Austin's premier music parking marketplace.
          </div>
        </div>
      </footer>
    </div>
  )
}
