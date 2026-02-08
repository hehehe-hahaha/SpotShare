import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import LeaserListingsPage from './pages/LeaserListingsPage'
import BuyerMapPage from './pages/BuyerMapPage'
import MyBookingsPage from './pages/MyBookingsPage'
import AuthCallbackPage from './pages/AuthCallbackPage'
import RoleSelectPage from './pages/RoleSelectPage'
import ProtectedRoute from './components/ProtectedRoute'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<HomePage />} />
          <Route path="login" element={<LoginPage />} />
          <Route path="auth/callback" element={<AuthCallbackPage />} />
          <Route
            path="role-select"
            element={
              <ProtectedRoute>
                <RoleSelectPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="dashboard"
            element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="dashboard/listings"
            element={
              <ProtectedRoute requireRole="leaser">
                <LeaserListingsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="dashboard/map"
            element={
              <ProtectedRoute requireRole="buyer">
                <BuyerMapPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="dashboard/bookings"
            element={
              <ProtectedRoute>
                <MyBookingsPage />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
