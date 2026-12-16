import { useEffect, useState } from 'react'
import api from './api/client.js'

function App() {
  const [backend, setBackend] = useState('checking...')

  useEffect(() => {
    api
      .get('/health')
      .then(() => setBackend('ok'))
      .catch(() => setBackend('error'))
  }, [])

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="bg-white p-8 rounded shadow text-center">
        <h1 className="text-2xl font-bold mb-2">CivicPulse Lite</h1>
        <p className="text-lg">Backend: {backend}</p>
      </div>
    </div>
  )
}

export default App
