import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import './App.css'
import Dashboard from './pages/Dashboard';
import SignupLoginPage from './pages/SignupLoginPage';

function App() {

  return (
    
      <BrowserRouter>
        <Routes>
          <Route path="/" element={ <Dashboard /> } />
          <Route path="/login" element={ <SignupLoginPage /> } />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    
  )
}

export default App
