import React, { useState, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { AuthContext } from '../context/AuthContext';
import { LogIn } from 'lucide-react';

const Login = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    name: '',
    phone: '',
    role: 'CONSUMER',
    city: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      let res;
      if (isLogin) {
        res = await api.post('/auth/login', {
          email: formData.email,
          password: formData.password
        });
      } else {
        res = await api.post('/auth/register', formData);
      }

      const { access_token, role, user_id } = res.data;
      login(access_token, role, user_id);
      
      if (role === 'ADMIN') navigate('/admin');
      else if (role === 'FARMER') navigate('/farmer-dashboard');
      else if (role === 'CONSUMER') navigate('/consumer-dashboard');
      else navigate('/');
      
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  return (
    <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '70vh' }}>
      <div className="glass-card" style={{ width: '100%', maxWidth: '480px', padding: '2.5rem' }}>
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ background: 'rgba(16,185,129,0.1)', width: '64px', height: '64px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem auto' }}>
            <LogIn color="var(--color-brand)" size={32} />
          </div>
          <h2>{isLogin ? 'Welcome Back' : 'Create an Account'}</h2>
          <p style={{ color: 'var(--text-secondary)' }}>
            {isLogin ? 'Log in to your Farm2Table account' : 'Join our direct farm-to-consumer marketplace'}
          </p>
        </div>

        {error && (
          <div style={{ background: 'rgba(239,68,68,0.1)', color: 'var(--color-danger)', padding: '1rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <>
              <div className="input-group">
                <label>Full Name</label>
                <input required type="text" name="name" value={formData.name} onChange={handleChange} className="input-field" placeholder="E.g., Amit Sharma" />
              </div>
              <div className="input-group">
                <label>Phone Number</label>
                <input type="text" name="phone" value={formData.phone} onChange={handleChange} className="input-field" placeholder="E.g., 9876543210" />
              </div>
              <div className="input-group">
                <label>I want to join as a:</label>
                <select name="role" value={formData.role} onChange={handleChange} className="input-field" style={{ appearance: 'none' }}>
                  <option value="CONSUMER">Consumer (Buy groceries)</option>
                  <option value="FARMER">Farmer (Sell produce)</option>
                </select>
              </div>
              <div className="input-group">
                <label>City</label>
                <select name="city" value={formData.city} onChange={handleChange} className="input-field" style={{ appearance: 'none' }} required>
                  <option value="">Select your city</option>
                  <option value="Delhi">Delhi</option>
                  <option value="Mumbai">Mumbai</option>
                  <option value="Bengaluru">Bengaluru</option>
                  <option value="Kolkata">Kolkata</option>
                  <option value="Chennai">Chennai</option>
                  <option value="Chandigarh">Chandigarh</option>
                  <option value="Hyderabad">Hyderabad</option>
                  <option value="Pune">Pune</option>
                  <option value="Jaipur">Jaipur</option>
                  <option value="Lucknow">Lucknow</option>
                </select>
              </div>
            </>
          )}

          <div className="input-group">
            <label>Email Address</label>
            <input required type="email" name="email" value={formData.email} onChange={handleChange} className="input-field" placeholder="name@example.com" />
          </div>

          <div className="input-group">
            <label>Password</label>
            <input required type="password" name="password" value={formData.password} onChange={handleChange} className="input-field" placeholder="••••••••" />
          </div>

          <button type="submit" disabled={loading} className="btn btn-primary" style={{ width: '100%', marginTop: '1rem', padding: '0.75rem' }}>
            {loading ? 'Processing...' : (isLogin ? 'Log In' : 'Sign Up')}
          </button>
        </form>

        <div style={{ textAlign: 'center', marginTop: '2rem', fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
          {isLogin ? "Don't have an account? " : "Already have an account? "}
          <button 
            onClick={() => { setIsLogin(!isLogin); setError(''); }} 
            style={{ background: 'none', border: 'none', color: 'var(--color-brand-light)', cursor: 'pointer', fontWeight: 600, padding: 0 }}
          >
            {isLogin ? 'Sign up' : 'Log in'}
          </button>
        </div>

        {isLogin && (
           <div style={{ marginTop: '2rem', padding: '1rem', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
             <p style={{fontWeight:'bold', marginBottom:'0.5rem', color:'var(--text-secondary)'}}>Demo Accounts (Password: anything):</p>
             <p><strong>Admin:</strong> admin@farm2table.com</p>
             <p><strong>Farmer:</strong> ramesh@gmail.com</p>
             <p><strong>Consumer:</strong> amit@gmail.com</p>
             <p><strong>Consumer 2:</strong> priya@gmail.com</p>
           </div>
        )}
      </div>
    </div>
  );
};

export default Login;
