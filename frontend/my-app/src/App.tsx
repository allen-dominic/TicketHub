import { BrowserRouter, Routes, Route, Navigate, Link } from "react-router-dom";
import './App.css'
import Dashboard from './pages/Dashboard';
import SignupLoginPage from './pages/SignupLoginPage';

function SectionPage({ title }: { title: string }) { //we can get rid of this once the pages for the routes are complete
  return (
    <main>
      <h1>{title}</h1>
      <Link to="/">Back to dashboard</Link>
    </main>
  );
}

function App() {

  return (
    
      <BrowserRouter>
        <Routes>
          <Route path="/" element={ <Dashboard /> } />
          <Route path="/login" element={ <SignupLoginPage /> } />
          <Route path="/movies" element={<SectionPage title="Movies" />} />
          <Route path="/showtimes" element={<SectionPage title="Showtimes" />} />
          <Route path="/my-tickets" element={<SectionPage title="My Tickets" />} />
          <Route path="/admin" element={<SectionPage title="Admin" />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    
  )
}

export default App
