import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="bg-white shadow p-4 flex justify-between items-center">
      <Link to="/" className="font-bold text-lg">CivicPulse Lite</Link>
      <div className="flex items-center gap-4">
        {user && (
          <>
            <span className="text-gray-600">
              {user.full_name} ({user.role})
            </span>
            <button
              onClick={handleLogout}
              className="bg-red-500 text-white px-3 py-1 rounded"
            >
              Logout
            </button>
          </>
        )}
        {!user && (
          <>
            <Link to="/login" className="text-blue-500">Login</Link>
            <Link to="/register" className="text-green-500">Register</Link>
          </>
        )}
      </div>
    </nav>
  )
}

export default Navbar
