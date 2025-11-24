import { useState, useEffect } from 'react';
import axios from 'axios';

export default function Transfer() {
  const [accounts, setAccounts] = useState([]);
  const [formData, setFormData] = useState({
    action: 'transfer', amount: '', internal_account_id: '', target_account_id: '',
    method: 'card', external_number: '', cvv: '', expiry: '', memo: ''
  });
  const [message, setMessage] = useState('');

  useEffect(() => {
    axios.get('/api/dashboard', { headers: { "Cache-Control": "no-cache" } }).then(res => {
        setAccounts(res.data.accounts);
        if(res.data.accounts.length > 0) {
            setFormData(f => ({...f, internal_account_id: res.data.accounts[0].account_number}));
        }
    });
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      await axios.post('/api/transfer', formData);
      setMessage('Transaction Successful!');
      setFormData(prev => ({...prev, amount: ''}));
    } catch (err) {
      setMessage('Error: ' + (err.response?.data?.message || 'Failed'));
    }
  };

  const handleChange = (e) => setFormData({...formData, [e.target.name]: e.target.value});

  return (
    <div className="card" style={{maxWidth: '600px', margin: '20px auto'}}>
      <h2>Move Money</h2>
      {message && <p className={message.includes('Error') ? 'error' : 'success'}>{message}</p>}
      
      <div style={{display: 'flex', gap: '10px', marginBottom: '20px'}}>
        {['transfer', 'deposit', 'withdraw'].map(a => (
            <button key={a} type="button" 
                className="btn" 
                style={{background: formData.action === a ? 'var(--accent)' : 'var(--secondary)'}}
                onClick={() => setFormData({...formData, action: a})}
            >
                {a.toUpperCase()}
            </button>
        ))}
      </div>

      <form onSubmit={handleSubmit}>
        <label>My Account:</label>
        <select name="internal_account_id" onChange={handleChange} value={formData.internal_account_id}>
            {accounts.map(a => <option key={a.account_number} value={a.account_number}>#{a.account_number} (${a.balance})</option>)}
        </select>

        <label>Amount:</label>
        <input type="number" name="amount" value={formData.amount} onChange={handleChange} required placeholder="0.00" />

        {formData.action === 'transfer' && (
            <>
                <label>Recipient Account ID:</label>
                <input name="target_account_id" onChange={handleChange} placeholder="Target Account #" />
            </>
        )}

        {(formData.action === 'deposit' || formData.action === 'withdraw') && (
            <div style={{background: '#f1f5f9', padding: '15px', borderRadius: '8px', margin: '10px 0'}}>
                <label>Method:</label>
                <select name="method" onChange={handleChange}>
                    <option value="card">Card</option>
                    <option value="bank">Bank (IBAN)</option>
                </select>
                <input name="external_number" placeholder={formData.method === 'card' ? 'Card Number' : 'IBAN'} onChange={handleChange} />
                {formData.method === 'card' && (
                    <div style={{display: 'flex', gap: '10px'}}>
                        <input name="cvv" placeholder="CVV" onChange={handleChange} maxLength={4} />
                        <input name="expiry" placeholder="Expiry (MM/YY)" onChange={handleChange} maxLength={5} />
                    </div>
                )}
            </div>
        )}

        <input name="memo" placeholder="Memo/Description" onChange={handleChange} />
        <button className="btn" style={{width: '100%', marginTop: '10px'}}>Submit Transaction</button>
      </form>
    </div>
  );
}