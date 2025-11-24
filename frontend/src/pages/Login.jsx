axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } })
import { useState } from 'react';
import axios from 'axios';
import { useNavigate, Link } from 'react-router-dom';

export default function Login({ setIsLoggedIn }) {
  const [formData, setFormData] = useState({ username: '', password: '' });
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/login', formData);
      
      if (setIsLoggedIn) setIsLoggedIn(true);
      
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.message || 'Login failed');
    }
  };

  return (
    <div className="card" style={{maxWidth: '400px', margin: '50px auto'}}>
      <h2>Login</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit}>
        <input placeholder="Username" onChange={e => setFormData({...formData, username: e.target.value})} />
        <input type="password" placeholder="Password" onChange={e => setFormData({...formData, password: e.target.value})} />
        <button className="btn" style={{width: '100%'}}>Sign In</button>
      </form>
      <p style={{marginTop: '20px'}}>
        Don't have an account? <Link to="/register">Register here</Link>
      </p>
    </div>
  );
}