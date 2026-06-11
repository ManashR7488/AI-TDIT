import React from 'react'
import Layout from './pages/Layout/Layout'
import { Route, Routes } from 'react-router-dom'
import Tenders from './pages/Tender/Tenders'
import Settings from './pages/Setting/Settings'
import Preferences from './pages/Preferences/Preferences'

const App = () => {
  return (
    <div className='h-screen w-full'>
      <Routes>
        <Route path='/' element={<Layout />} >
          {/* Define nested routes here if needed */}
          <Route  index  element={<Tenders />} />
          <Route path='/preferences' element={<Preferences />} />
          <Route path='/settings' element={<Settings />} />
        </Route>
      </Routes>
    </div>
  )
}

export default App