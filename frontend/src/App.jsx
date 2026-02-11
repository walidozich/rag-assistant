import React from 'react'
import ChatWidget from './components/ChatWidget'
import './index.css'

function App() {
  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '2rem'
    }}>
      <ChatWidget />
    </div>
  )
}

export default App
