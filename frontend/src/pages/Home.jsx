import { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';

export default function Home({ isLoggedIn }) {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    axios.get('/api/stats')
      .then(res => setStats(res.data))
      .catch(err => console.error("Failed to load stats", err));
  }, []);

  if (!stats) {
    return <div className="container" style={{textAlign: 'center', marginTop: '50px'}}>Loading stats...</div>;
  }

  return (
    <div className="container" style={{textAlign: 'center', marginTop: '40px'}}>
      <h1 style={{fontSize: '2.5rem', marginBottom: '10px'}}>Better than your bank.</h1>
      <p style={{color: '#64748b', marginBottom: '40px'}}>Banking that's truly out of this world.</p>

      {}
      {!isLoggedIn && (
        <div style={{display: 'flex', gap: '20px', justifyContent: 'center', marginBottom: '60px'}}>
            <Link to="/register" className="btn" style={{background: '#3b82f6', fontSize: '1.1rem'}}>Get Started</Link>
            <Link to="/login" className="btn" style={{background: 'white', color: '#0f172a', border: '1px solid #cbd5e1'}}>Login</Link>
        </div>
      )}

      {}
      <div style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px'}}>
        <div className="card">
            <h2>{stats.customers}</h2>
            <p>Happy Customers</p>
        </div>
        <div className="card">
            <h2>{stats.transactions}</h2>
            <p>Transactions Processed</p>
        </div>
        <div className="card">
            { }
            <h2>${stats.holdings?.toLocaleString()}</h2> 
            <p>Total Assets</p>
        </div>
        <div className="card">
            <h2>{stats.branches}</h2>
            <p>Global Branches</p>
        </div>
      </div>
    </div>
  );
}