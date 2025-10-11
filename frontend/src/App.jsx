import { useState } from 'react'

function App() {
  const [message, setMessage] = useState('Loading...')

  // Test API connection
  const testAPI = async () => {
    try {
      const response = await fetch('http://localhost:8000/health')
      const data = await response.json()
      setMessage(`Backend: ${data.status}`)
    } catch (error) {
      setMessage('Backend connection failed')
    }
  }

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="card max-w-md w-full">
        <h1 className="text-3xl font-bold text-gray-800 mb-4">
          Fuel Tracker MVP
        </h1>
        <p className="text-gray-600 mb-4">
          Phase 1: Setup Complete ✅
        </p>
        <button onClick={testAPI} className="btn-primary w-full">
          Test Backend Connection
        </button>
        <p className="mt-4 text-sm text-gray-700">{message}</p>
      </div>
    </div>
  )
}

export default App
