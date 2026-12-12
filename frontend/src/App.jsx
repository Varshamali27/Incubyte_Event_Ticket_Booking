
import { useState, useEffect, useRef } from 'react'
import { apiRequest } from './api'
import './App.css'

function App() {
  const [activePage, setActivePage] = useState('events')
  const [events, setEvents] = useState([])
  const [bookings, setBookings] = useState([])
  const [quantities, setQuantities] = useState({})
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [search, setSearch] = useState('')
  const [message, setMessage] = useState('')
  const [accessToken, setAccessToken] = useState(
    localStorage.getItem('accessToken') || ''
  )

  const bookingLocks = useRef(new Set())
  const [bookingInProgress, setBookingInProgress] = useState({})

  async function loadEvents() {
    try {
      const data = await apiRequest('/events')
      setEvents(Array.isArray(data) ? data : data.results || [])
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function loadBookings() {
    try {
      const data = await apiRequest('/bookings/me')
      setBookings(Array.isArray(data) ? data : data.results || [])
    } catch (error) {
      setMessage(error.message)
    }
  }

  useEffect(() => {
    loadEvents()
  }, [])

  async function handleRegister(event) {
    event.preventDefault()
    setMessage('')

    try {
      await apiRequest('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ username, email, password }),
      })

      setMessage('Registration successful! Please log in.')
      setActivePage('login')
      setUsername('')
      setEmail('')
      setPassword('')
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function handleLogin(event) {
    event.preventDefault()
    setMessage('')

    try {
      const data = await apiRequest('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      })

      localStorage.setItem('accessToken', data.access)
      setAccessToken(data.access)
      setMessage('Login successful!')
      setPassword('')
      setActivePage('events')
      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function handleSearch(event) {
    event.preventDefault()
    setMessage('')

    try {
      const data = await apiRequest(
        `/events/search?search=${encodeURIComponent(search.trim())}`
      )

      const searchResults = Array.isArray(data)
        ? data
        : data.results || []

      setEvents(searchResults)

      if (searchResults.length === 0) {
        setMessage('No events found matching your search.')
      }
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function handleBookEvent(eventId) {
    if (bookingLocks.current.has(eventId)) {
      return
    }

    const quantity = Number(quantities[eventId] || 1)

    if (!Number.isInteger(quantity) || quantity < 1) {
      setMessage('Please enter at least 1 ticket.')
      return
    }

    bookingLocks.current.add(eventId)

    setBookingInProgress((previous) => ({
      ...previous,
      [eventId]: true,
    }))

    setMessage('Booking your tickets...')

    try {
      const data = await apiRequest(`/events/${eventId}/book`, {
        method: 'POST',
        body: JSON.stringify({ tickets: quantity }),
      })

      setMessage(data.message || 'Tickets booked successfully!')
      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    } finally {
      bookingLocks.current.delete(eventId)

      setBookingInProgress((previous) => ({
        ...previous,
        [eventId]: false,
      }))
    }
  }

  async function handleCancelBooking(bookingId) {
    setMessage('')

    try {
      const data = await apiRequest(`/bookings/${bookingId}/cancel`, {
        method: 'POST',
      })

      setMessage(data.message || 'Booking cancelled successfully!')
      await loadBookings()
      await loadEvents()
    } catch (error) {
      setMessage(error.message)
    }
  }

  function handleLogout() {
    localStorage.removeItem('accessToken')
    setAccessToken('')
    setBookings([])
    setMessage('You have logged out.')
    setActivePage('events')
  }

  return (
    <div className="app">
      <header className="navbar">
        <h2>EventEase</h2>

        <nav>
          <button
            onClick={() => {
              setActivePage('events')
              loadEvents()
            }}
          >
            Events
          </button>

          {!accessToken && (
            <>
              <button
                onClick={() => {
                  setMessage('')
                  setActivePage('login')
                }}
              >
                Login
              </button>

              <button
                onClick={() => {
                  setMessage('')
                  setActivePage('register')
                }}
              >
                Register
              </button>
            </>
          )}

          {accessToken && (
            <>
              <button
                onClick={() => {
                  setMessage('')
                  setActivePage('bookings')
                  loadBookings()
                }}
              >
                My Bookings
              </button>

              <button onClick={handleLogout}>
                Logout
              </button>
            </>
          )}
        </nav>
      </header>

      <main>
        {message && <p className="message">{message}</p>}

        {activePage === 'events' && (
          <section className="welcome">
            <h1>Discover Amazing Events</h1>
            <p>Find events, book your tickets and make memories.</p>

            <form className="search" onSubmit={handleSearch}>
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search events by name, venue or category"
              />

              <button type="submit">Search</button>
            </form>

            <h2>Upcoming Events</h2>

            <div className="event-list">
              {events.length === 0 ? (
                <p className="empty">No upcoming events found.</p>
              ) : (
                events.map((event) => {
                  const eventStarted =
                    new Date(event.date_time) <= new Date()

                  const soldOut = event.seats_available < 1
                  const isBooking = bookingInProgress[event.id]

                  return (
                    <div className="event-card" key={event.id}>
                      <h3>{event.name}</h3>

                      <p>Venue: {event.venue}</p>
                      <p>Category: {event.category}</p>
                      <p>Price: ₹{event.ticket_price}</p>
                      <p>Available seats: {event.seats_available}</p>

                      <p>
                        Date: {new Date(event.date_time).toLocaleString()}
                      </p>

                      {accessToken && (
                        <>
                          <input
                            type="number"
                            min="1"
                            max={event.seats_available}
                            value={quantities[event.id] || 1}
                            onChange={(e) =>
                              setQuantities({
                                ...quantities,
                                [event.id]: e.target.value,
                              })
                            }
                            disabled={
                              eventStarted || soldOut || isBooking
                            }
                            placeholder="Number of tickets"
                          />

                          <button
                            onClick={() => handleBookEvent(event.id)}
                            disabled={
                              eventStarted || soldOut || isBooking
                            }
                          >
                            {eventStarted
                              ? 'Event Started'
                              : soldOut
                                ? 'Sold Out'
                                : isBooking
                                  ? 'Booking...'
                                  : 'Book Tickets'}
                          </button>
                        </>
                      )}

                      {!accessToken && (
                        <p>Please log in to book tickets.</p>
                      )}
                    </div>
                  )
                })
              )}
            </div>
          </section>
        )}

        {activePage === 'register' && (
          <form className="auth-card" onSubmit={handleRegister}>
            <h1>Create Account</h1>

            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Username"
              required
            />

            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email"
              required
            />

            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Password (minimum 8 characters)"
              minLength={8}
              required
            />

            <button type="submit">Register</button>
          </form>
        )}

        {activePage === 'login' && (
          <form className="auth-card" onSubmit={handleLogin}>
            <h1>Welcome Back</h1>

            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Username"
              required
            />

            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Password"
              required
            />

            <button type="submit">Login</button>
          </form>
        )}

        {activePage === 'bookings' && (
          <section className="welcome">
            <h1>My Bookings</h1>

            {bookings.length === 0 ? (
              <p className="empty">You have no bookings yet.</p>
            ) : (
              <div className="event-list">
                {bookings.map((booking) => (
                  <div className="event-card" key={booking.id}>
                    <h3>
                      {booking.event_name ||
                        booking.event?.name ||
                        `Event #${booking.event}`}
                    </h3>

                    <p>Tickets: {booking.tickets}</p>
                    <p>Total price: ₹{booking.total_price}</p>
                    <p>Status: {booking.status}</p>

                    <p>
                      Booked on:{' '}
                      {new Date(booking.booked_at).toLocaleString()}
                    </p>

                    {String(booking.status).toLowerCase() !== 'cancelled' && (
                      <button
                        onClick={() => handleCancelBooking(booking.id)}
                      >
                        Cancel Booking
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  )
}

export default App
