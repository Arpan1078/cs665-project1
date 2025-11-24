axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } })

import { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate, Link } from 'react-router-dom';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const navigate = useNavigate();

  const fetchData = async () => {
    try {
      const res = await axios.get('/api/dashboard');
      setData(res.data);
    } catch (err) {
      navigate('/login'); 
    }
  };

  useEffect(() => {
    fetchData(); 
    const interval = setInterval(fetchData, 5000); //5s
    return () => clearInterval(interval);
  }, []);

  if (!data) return <div className="container">Loading data...</div>;

  return (
    <div className="container">
      <h1>Hi, {data.name.split(' ')[0]}!</h1>
      <h3>What are you exploring today?</h3>
      
      <div style={{display: 'flex', gap: '20px', marginBottom: '20px'}}>
        <Link to="/profile" className="btn" style={{background: '#334155'}}>Manage Profile</Link> 
        <Link to="/transfer" className="btn" style={{background: '#334155'}}>Transfer Funds</Link> 
        <Link to="/open-account" className="btn" style={{background: '#334155'}}>Open Account</Link>
      </div>

      <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px'}}>
        {}
        <div>
            <h3>Your Accounts</h3>
            {data.accounts.map(acc => (
                <div key={acc.account_number} className="card" style={{background: '#1e293b', color: 'white'}}>
                    <p style={{opacity: 0.8}}>Account #{acc.account_number}</p>
                    <h1 style={{margin: '10px 0'}}>${acc.balance.toFixed(2)}</h1>
                    <span style={{background: '#22c55e', padding: '2px 8px', borderRadius: '4px', fontSize: '12px'}}>{acc.status}</span>
                </div>
            ))}
        </div>

        {}
        <div className="card">
            <h3>Recent Transactions</h3>
            {data.transactions.length === 0 ? <p>No transactions yet.</p> : (
                <table style={{width: '100%', borderCollapse: 'collapse'}}>
                    <thead><tr style={{textAlign: 'left'}}><th>Desc</th><th>Amount</th></tr></thead>
                    <tbody>
                        {data.transactions.map(tx => (
                            <tr key={tx.id} style={{borderBottom: '1px solid #eee'}}>
                                <td style={{padding: '8px 0'}}>{tx.description} <br/><small style={{color:'gray'}}>{tx.tx_time}</small></td>
                                <td style={{fontWeight: 'bold', color: tx.description.includes('Deposit') ? 'green' : 'red'}}>
                                    ${tx.amount}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
      </div>
    </div>
  );
}