axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } })

import { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

export default function OpenAccount() {
  const [card, setCard] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/open', { request_card: card });
      alert('Account Opened Successfully!');
      navigate('/dashboard');
    } catch (err) {
      alert('Failed to open account');
    }
  };

  return (
    <div className="card" style={{maxWidth: '400px', margin: '50px auto'}}>
      <h2>Open New Account</h2>
      <form onSubmit={handleSubmit}>
        <p style={{marginBottom: '20px', color: '#64748b'}}>
            New accounts start with a $0.00 balance. You can fund them via Transfer after creation.
        </p>
        
        <div style={{margin: '20px 0'}}>
            <label style={{display: 'flex', alignItems: 'center', gap: '10px'}}>
                <input type="checkbox" style={{width: 'auto'}} checked={card} onChange={e => setCard(e.target.checked)} />
                Request Debit Card?
            </label>
        </div>

        <button className="btn" style={{width: '100%'}}>Open Account</button>
      </form>
    </div>
  );
}