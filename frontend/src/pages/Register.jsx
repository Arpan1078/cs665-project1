import { useState, useEffect } from 'react';
import axios from 'axios';
import toast from 'react-hot-toast';
import { useNavigate } from 'react-router-dom';

axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } })

export default function Register() {
  const navigate = useNavigate();
  
  const [formData, setFormData] = useState({
    username: '', password: '', password_confirmation: '', 
    first_name: '', last_name: '', email: '', phone_number: '', 
    ssn: '', date_of_birth: '', street: '', apt: '', 
    city: '', state: '', zip_code: '', banker_id: ''
  });
  
  const [setupData, setSetupData] = useState({ branches: [], bankers: [] });
  const [error, setError] = useState('');

  useEffect(() => {
    axios.get('/api/setup')
      .then(res => {
        if (res.data && res.data.bankers) {
            setSetupData(res.data);
        }
      })
      .catch(err => {
        console.error("Setup API Failed:", err);
      });
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/register', formData);
      toast.success("Account created! Please login.");
      navigate('/login');
    } catch (err) {
      const msg = err.response?.data?.message || "Registration failed";
      toast.error(msg);
      setError(msg);
    }
  };

  const handleChange = (e) => setFormData({...formData, [e.target.name]: e.target.value});

  return (
    <div className="card">
      <h2>Create Account</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit} style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px'}}>
        <input name="username" placeholder="Username" onChange={handleChange} required />
        <input name="email" placeholder="Email" onChange={handleChange} required />
        
        <input type="password" name="password" placeholder="Password" onChange={handleChange} required />
        <input type="password" name="password_confirmation" placeholder="Confirm Password" onChange={handleChange} required />
        
        <input name="first_name" placeholder="First Name" onChange={handleChange} required />
        <input name="last_name" placeholder="Last Name" onChange={handleChange} required />
        
        <input name="date_of_birth" placeholder="DOB (YYYYMMDD)" onChange={handleChange} required />
        <input name="ssn" placeholder="SSN" onChange={handleChange} required />
        
        <input name="phone_number" placeholder="Phone" onChange={handleChange} required />
        <input name="street" placeholder="Street Address" onChange={handleChange} required />
        <input name="apt" placeholder="Apt (Optional)" onChange={handleChange} />
        
        <input name="city" placeholder="City" onChange={handleChange} required />
        <input name="state" placeholder="State (e.g. NY)" maxLength={2} onChange={handleChange} required />
        <input name="zip_code" placeholder="Zip Code" onChange={handleChange} required />

        <select name="banker_id" onChange={handleChange} required style={{gridColumn: 'span 2'}}>
            <option value="">Select a Banker</option>
            {}
            {(setupData.bankers || []).map(b => (
                <option key={b.id} value={b.id}>{b.first_name} {b.last_name}</option>
            ))}
        </select>

        <button className="btn" style={{gridColumn: 'span 2'}}>Register</button>
      </form>
    </div>
  );
}