axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } })

import { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

export default function Profile() {
  const [formData, setFormData] = useState({});
  const [msg, setMsg] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    axios.get('/api/profile/info')
      .then(res => setFormData(res.data.data))
      .catch(() => navigate('/login'));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/profile/update', formData);
      setMsg('Profile Updated!');
    } catch (err) {
      setMsg('Error: ' + (err.response?.data?.message || 'Update failed'));
    }
  };

  const handleChange = (e) => setFormData({...formData, [e.target.name]: e.target.value});

  if (!formData.email) return <div className="container">Loading Profile...</div>;

  return (
    <div className="card" style={{maxWidth: '600px', margin: '20px auto'}}>
      <h2>Edit Profile</h2>
      {msg && <p className={msg.includes('Error') ? 'error' : 'success'}>{msg}</p>}
      <form onSubmit={handleSubmit}>
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px'}}>
            <input name="first_name" value={formData.first_name || ''} onChange={handleChange} placeholder="First Name" />
            <input name="last_name" value={formData.last_name || ''} onChange={handleChange} placeholder="Last Name" />
        </div>
        <input name="email" value={formData.email || ''} onChange={handleChange} placeholder="Email" />
        <input name="phone_number" value={formData.phone_number || ''} onChange={handleChange} placeholder="Phone" />
        
        <input name="street" value={formData.street || ''} onChange={handleChange} placeholder="Street" />
        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px'}}>
            <input name="city" value={formData.city || ''} onChange={handleChange} placeholder="City" />
            <input name="state" value={formData.state || ''} onChange={handleChange} placeholder="State" maxLength={2} />
        </div>
        <input name="zip_code" value={formData.zip_code || ''} onChange={handleChange} placeholder="Zip" />
        
        <button className="btn" style={{marginTop: '10px'}}>Save Changes</button>
      </form>
    </div>
  );
}