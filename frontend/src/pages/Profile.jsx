import React, { useState, useEffect, useContext } from 'react';
import api from '../api';
import { AuthContext } from '../context/AuthContext';
import { User, MapPin, Mail, Phone, Shield, Save, CheckCircle } from 'lucide-react';

const Profile = () => {
  const { user } = useContext(AuthContext);
  const [profile, setProfile] = useState(null);
  const [address, setAddress] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  // Editable fields
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [city, setCity] = useState('');

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      const res = await api.get('/users/me');
      setProfile(res.data);
      setName(res.data.name || '');
      setPhone(res.data.phone || '');

      try {
        const addrRes = await api.get('/users/me/address');
        setAddress(addrRes.data);
        setCity(addrRes.data.city || '');
      } catch {
        // No address yet
        setCity('');
      }
    } catch (err) {
      setError('Failed to load profile');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    setSuccess('');

    try {
      // Update user info
      await api.put('/users/me', { name, phone });

      // Update/create address with city
      await api.put('/users/me/address', { city });

      setSuccess('Profile updated successfully!');
      fetchProfile();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update profile');
    } finally {
      setSaving(false);
    }
  };

  const cities = [
    'Delhi', 'Mumbai', 'Bengaluru', 'Kolkata', 'Chennai',
    'Chandigarh', 'Hyderabad', 'Pune', 'Jaipur', 'Lucknow'
  ];

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '50vh' }}>
        <div className="spinner" />
      </div>
    );
  }

  const roleBadge = {
    CONSUMER: { color: '#22c55e', bg: 'rgba(34,197,94,0.1)', label: '🛒 Consumer' },
    FARMER: { color: '#f59e0b', bg: 'rgba(245,158,11,0.1)', label: '🌾 Farmer' },
    ADMIN: { color: '#8b5cf6', bg: 'rgba(139,92,246,0.1)', label: '🛡️ Admin' },
  }[profile?.role] || { color: '#666', bg: '#333', label: profile?.role };

  return (
    <div style={{ maxWidth: '700px', margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '2rem' }}>
        <div style={{ background: 'rgba(16,185,129,0.1)', width: '56px', height: '56px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <User color="var(--color-brand)" size={28} />
        </div>
        <div>
          <h1 style={{ margin: 0 }}>My Profile</h1>
          <p style={{ color: 'var(--text-secondary)', margin: 0 }}>Manage your account information</p>
        </div>
      </div>

      {success && (
        <div style={{ background: 'rgba(34,197,94,0.1)', color: '#22c55e', padding: '1rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.9rem' }}>
          <CheckCircle size={18} /> {success}
        </div>
      )}

      {error && (
        <div style={{ background: 'rgba(239,68,68,0.1)', color: 'var(--color-danger)', padding: '1rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
          {error}
        </div>
      )}

      {/* Account Info Card */}
      <div className="glass-card" style={{ padding: '2rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', paddingBottom: '1rem', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
          <h2 style={{ margin: 0, fontSize: '1.2rem' }}>Account Information</h2>
          <span style={{
            color: roleBadge.color,
            background: roleBadge.bg,
            padding: '0.3rem 0.8rem',
            borderRadius: '999px',
            fontSize: '0.85rem',
            fontWeight: 600,
          }}>
            {roleBadge.label}
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
          <div style={{ padding: '1rem', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '0.5rem' }}>
              <Mail size={14} /> Email
            </div>
            <p style={{ fontWeight: 600, margin: 0, fontSize: '0.95rem' }}>{profile?.email}</p>
          </div>
          <div style={{ padding: '1rem', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '0.5rem' }}>
              <Shield size={14} /> User ID
            </div>
            <p style={{ fontWeight: 600, margin: 0, fontSize: '0.95rem' }}>#{profile?.user_id}</p>
          </div>
        </div>

        {profile?.created_at && (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', margin: 0 }}>
            Member since {new Date(profile.created_at).toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' })}
          </p>
        )}
      </div>

      {/* Edit Profile Form */}
      <div className="glass-card" style={{ padding: '2rem' }}>
        <h2 style={{ margin: '0 0 1.5rem 0', fontSize: '1.2rem', paddingBottom: '1rem', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
          Edit Profile
        </h2>

        <form onSubmit={handleSave}>
          <div className="input-group">
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <User size={16} /> Full Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="input-field"
              placeholder="Your full name"
              required
            />
          </div>

          <div className="input-group">
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Phone size={16} /> Phone Number
            </label>
            <input
              type="text"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="input-field"
              placeholder="Your phone number"
            />
          </div>

          <div className="input-group">
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <MapPin size={16} /> City
              {user?.role === 'CONSUMER' && (
                <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 400 }}>
                  (You'll only see products from farmers in your city)
                </span>
              )}
            </label>
            <select
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="input-field"
              style={{ appearance: 'none' }}
              required
            >
              <option value="">Select your city</option>
              {cities.map(c => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          {!city && (
            <div style={{ background: 'rgba(245,158,11,0.1)', color: '#f59e0b', padding: '0.75rem 1rem', borderRadius: 'var(--radius-md)', marginBottom: '1rem', fontSize: '0.85rem' }}>
              ⚠️ Please set your city to see products from local farmers in the marketplace.
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="btn btn-primary"
            style={{ width: '100%', marginTop: '0.5rem', padding: '0.75rem', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}
          >
            <Save size={18} />
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default Profile;
