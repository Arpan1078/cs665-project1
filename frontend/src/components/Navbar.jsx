import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

export default function Navbar({ isLoggedIn, setIsLoggedIn }) {
  const [isOpen, setIsOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    fetch('/api/logout', { method: 'POST' }).then(() => {
        setIsLoggedIn(false); // Update App state
        setIsOpen(false);     // Close menu
        navigate('/');        // Go home
    });
  };

  return (
    <nav className="navbar">
      <Link to="/">
        <img src="/logo.png" alt="Astra Bank" className="nav-logo" />
      </Link>

      <button className="hamburger" onClick={() => setIsOpen(!isOpen)}>
        {isOpen ? '✕' : '☰'}
      </button>

      <div className={`nav-links ${isOpen ? 'open' : ''}`}>
        
        {/* LOGGED IN LINKS */}
        {isLoggedIn ? (
          <>
            <Link to="/dashboard" onClick={() => setIsOpen(false)}>Dashboard</Link>
            <Link to="/transfer" onClick={() => setIsOpen(false)}>Transfer</Link>
            <Link to="/profile" onClick={() => setIsOpen(false)}>Profile</Link>
            <Link to="/open-account" onClick={() => setIsOpen(false)}>Open Account</Link>
            <button className="logout-btn" onClick={handleLogout}>Logout</button>
          </>
        ) : (
          <>
             <Link to="/login" onClick={() => setIsOpen(false)}>Register / Login</Link>
          </>
        )}
        
      </div>
    </nav>
  );
}