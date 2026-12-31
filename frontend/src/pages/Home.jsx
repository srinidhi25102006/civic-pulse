import { useAuth } from '../context/AuthContext.jsx'

function Home() {
  const { user } = useAuth()

  return (
    <div className="min-h-screen flex flex-col bg-gray-100">
      <div className="flex-1 flex items-center justify-center">
        <div className="bg-white p-8 rounded shadow text-center">
          <h1 className="text-2xl font-bold mb-2">CivicPulse Lite</h1>
          {user && (
            <p className="text-lg">
              Hello {user.full_name} ({user.role})
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

export default Home
