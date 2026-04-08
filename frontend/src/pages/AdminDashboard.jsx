import React, { useState, useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { AuthContext } from '../context/AuthContext';
import {
  Shield, Users, UserCheck, UserX, Clock, Package,
  CheckCircle, XCircle, ChevronDown, Search, Leaf,
  MapPin, Mail, Phone, Calendar, TrendingUp, Eye
} from 'lucide-react';

const AdminDashboard = () => {
  const { user } = useContext(AuthContext);
  const navigate = useNavigate();

  const [stats, setStats] = useState(null);
  const [farmers, setFarmers] = useState([]);
  const [filter, setFilter] = useState('ALL');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);
  const [expandedFarmer, setExpandedFarmer] = useState(null);
  const [successMsg, setSuccessMsg] = useState('');
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    if (!user || user.role !== 'ADMIN') {
      navigate('/login');
      return;
    }
    fetchData();
  }, [user]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [statsRes, farmersRes] = await Promise.all([
        api.get('/admin/stats'),
        api.get('/admin/farmers'),
      ]);
      setStats(statsRes.data);
      setFarmers(farmersRes.data);
    } catch (err) {
      setErrorMsg('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const handleVerify = async (farmerId, action) => {
    setActionLoading(farmerId);
    setSuccessMsg('');
    setErrorMsg('');
    try {
      const res = await api.put(`/admin/farmers/${farmerId}/verify`, { action });
      setSuccessMsg(res.data.message);
      await fetchData();
    } catch (err) {
      setErrorMsg(err.response?.data?.detail || 'Action failed');
    } finally {
      setActionLoading(null);
    }
  };

  const filteredFarmers = farmers.filter(f => {
    const matchesFilter =
      filter === 'ALL' ||
      (filter === 'PENDING' && (!f.verified && f.verification_status !== 'REJECTED')) ||
      (filter === 'VERIFIED' && f.verified) ||
      (filter === 'REJECTED' && f.verification_status === 'REJECTED');
    const matchesSearch =
      !search ||
      f.farmer_name.toLowerCase().includes(search.toLowerCase()) ||
      (f.email && f.email.toLowerCase().includes(search.toLowerCase()));
    return matchesFilter && matchesSearch;
  });

  const pendingCount = farmers.filter(f => !f.verified && f.verification_status !== 'REJECTED').length;

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{
            width: 48, height: 48, border: '3px solid rgba(245,158,11,0.2)',
            borderTop: '3px solid var(--color-accent)', borderRadius: '50%',
            animation: 'spin 0.8s linear infinite', margin: '0 auto 1rem auto',
          }} />
          <p style={{ color: 'var(--text-secondary)' }}>Loading admin portal...</p>
          <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
        </div>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 1100, margin: '0 auto' }}>
      {/* ── Header ── */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '2rem' }}>
        <div style={{
          background: 'linear-gradient(135deg, rgba(245,158,11,0.2), rgba(245,158,11,0.05))',
          width: 56, height: 56, borderRadius: 16,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          border: '1px solid rgba(245,158,11,0.3)',
        }}>
          <Shield size={28} color="var(--color-accent)" />
        </div>
        <div>
          <h1 style={{ fontSize: '1.75rem', marginBottom: '0.15rem' }}>Admin Portal</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
            Manage farmer verifications and platform oversight
          </p>
        </div>
      </div>

      {/* ── Notifications ── */}
      {successMsg && (
        <div style={{
          background: 'rgba(16,185,129,0.1)', color: 'var(--color-brand-light)',
          padding: '1rem 1.25rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem',
          display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.95rem',
          border: '1px solid rgba(16,185,129,0.2)', animation: 'fadeIn 0.3s ease-out',
        }}>
          <CheckCircle size={18} /> {successMsg}
        </div>
      )}
      {errorMsg && (
        <div style={{
          background: 'rgba(239,68,68,0.1)', color: 'var(--color-danger)',
          padding: '1rem 1.25rem', borderRadius: 'var(--radius-md)', marginBottom: '1.5rem',
          display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.95rem',
          border: '1px solid rgba(239,68,68,0.2)',
        }}>
          <XCircle size={18} /> {errorMsg}
        </div>
      )}

      {/* ── Stats Cards ── */}
      {stats && (
        <div style={{
          display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
          gap: '1rem', marginBottom: '2rem',
        }}>
          {[
            { label: 'Total Users', value: stats.total_users, icon: Users, color: '#60a5fa', bg: 'rgba(96,165,250,0.1)' },
            { label: 'Total Farmers', value: stats.total_farmers, icon: Leaf, color: '#34d399', bg: 'rgba(52,211,153,0.1)' },
            { label: 'Pending Review', value: stats.pending_farmers, icon: Clock, color: '#fbbf24', bg: 'rgba(251,191,36,0.1)' },
            { label: 'Verified', value: stats.verified_farmers, icon: UserCheck, color: '#10b981', bg: 'rgba(16,185,129,0.1)' },
            { label: 'Rejected', value: stats.rejected_farmers, icon: UserX, color: '#f87171', bg: 'rgba(248,113,113,0.1)' },
            { label: 'Products', value: stats.total_products, icon: Package, color: '#a78bfa', bg: 'rgba(167,139,250,0.1)' },
          ].map(({ label, value, icon: Icon, color, bg }) => (
            <div key={label} className="glass-card" style={{ padding: '1.25rem', cursor: 'default' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <div style={{
                  background: bg, width: 42, height: 42, borderRadius: 12,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                }}>
                  <Icon size={20} color={color} />
                </div>
                <div>
                  <p style={{ fontSize: '1.5rem', fontWeight: 700, lineHeight: 1, color }}>{value}</p>
                  <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: 2 }}>{label}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* ── Farmer Management Section ── */}
      <div className="glass-card" style={{ padding: '1.75rem', marginBottom: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
          <h2 style={{ fontSize: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: 0 }}>
            <Users size={22} color="var(--color-accent)" />
            Farmer Management
            {pendingCount > 0 && (
              <span style={{
                background: 'rgba(245,158,11,0.15)', color: 'var(--color-accent)',
                fontSize: '0.75rem', padding: '0.2rem 0.6rem', borderRadius: 'var(--radius-full)',
                fontWeight: 600, marginLeft: '0.25rem',
              }}>
                {pendingCount} pending
              </span>
            )}
          </h2>

          {/* Search */}
          <div style={{ position: 'relative', minWidth: 240 }}>
            <Search size={16} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              placeholder="Search by name or email..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              className="input-field"
              style={{ paddingLeft: '2.25rem', fontSize: '0.875rem' }}
            />
          </div>
        </div>

        {/* Filter Tabs */}
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
          {['ALL', 'PENDING', 'VERIFIED', 'REJECTED'].map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              style={{
                padding: '0.45rem 1rem', borderRadius: 'var(--radius-full)',
                border: filter === f ? '1px solid var(--color-accent)' : '1px solid rgba(255,255,255,0.1)',
                background: filter === f ? 'rgba(245,158,11,0.15)' : 'transparent',
                color: filter === f ? 'var(--color-accent)' : 'var(--text-secondary)',
                cursor: 'pointer', fontSize: '0.85rem', fontWeight: 500,
                transition: 'all 0.2s',
              }}
            >
              {f === 'ALL' ? `All (${farmers.length})` :
               f === 'PENDING' ? `Pending (${pendingCount})` :
               f === 'VERIFIED' ? `Verified (${farmers.filter(x => x.verified).length})` :
               `Rejected (${farmers.filter(x => x.verification_status === 'REJECTED').length})`}
            </button>
          ))}
        </div>

        {/* Farmer Cards */}
        {filteredFarmers.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}>
            <Users size={48} style={{ margin: '0 auto 1rem auto', opacity: 0.3 }} />
            <p>No farmers found matching your criteria.</p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {filteredFarmers.map(farmer => {
              const isPending = !farmer.verified && farmer.verification_status !== 'REJECTED';
              const isVerified = farmer.verified;
              const isRejected = farmer.verification_status === 'REJECTED';
              const isExpanded = expandedFarmer === farmer.farmer_id;

              return (
                <div
                  key={farmer.farmer_id}
                  style={{
                    background: isPending
                      ? 'rgba(245,158,11,0.04)'
                      : 'var(--bg-secondary)',
                    border: isPending
                      ? '1px solid rgba(245,158,11,0.2)'
                      : '1px solid rgba(255,255,255,0.06)',
                    borderRadius: 'var(--radius-lg)',
                    overflow: 'hidden',
                    transition: 'all 0.2s',
                  }}
                >
                  {/* Main Row */}
                  <div
                    style={{
                      padding: '1.15rem 1.5rem',
                      display: 'grid',
                      gridTemplateColumns: '1fr auto auto',
                      alignItems: 'center',
                      gap: '1rem',
                      cursor: 'pointer',
                    }}
                    onClick={() => setExpandedFarmer(isExpanded ? null : farmer.farmer_id)}
                  >
                    {/* Name + Info */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                      <div style={{
                        width: 44, height: 44, borderRadius: 12,
                        background: isVerified
                          ? 'linear-gradient(135deg, rgba(16,185,129,0.2), rgba(16,185,129,0.05))'
                          : isPending
                          ? 'linear-gradient(135deg, rgba(245,158,11,0.2), rgba(245,158,11,0.05))'
                          : 'linear-gradient(135deg, rgba(239,68,68,0.2), rgba(239,68,68,0.05))',
                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                        flexShrink: 0,
                      }}>
                        <Leaf
                          size={20}
                          color={isVerified ? 'var(--color-brand-light)' : isPending ? 'var(--color-accent)' : 'var(--color-danger)'}
                        />
                      </div>
                      <div>
                        <p style={{ fontWeight: 600, fontSize: '1rem', lineHeight: 1.2 }}>
                          {farmer.farmer_name}
                        </p>
                        <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: 2 }}>
                          {farmer.email} · ID #{farmer.farmer_id}
                        </p>
                      </div>
                    </div>

                    {/* Status Badge */}
                    <span
                      className="badge"
                      style={{
                        background: isVerified
                          ? 'rgba(16,185,129,0.1)'
                          : isPending
                          ? 'rgba(245,158,11,0.1)'
                          : 'rgba(239,68,68,0.1)',
                        color: isVerified
                          ? 'var(--color-brand-light)'
                          : isPending
                          ? 'var(--color-accent)'
                          : 'var(--color-danger)',
                      }}
                    >
                      {isVerified ? '✓ Verified' : isPending ? '⏳ Pending' : '✕ Rejected'}
                    </span>

                    {/* Expand Icon */}
                    <ChevronDown
                      size={18}
                      color="var(--text-muted)"
                      style={{
                        transition: 'transform 0.2s',
                        transform: isExpanded ? 'rotate(180deg)' : 'rotate(0deg)',
                      }}
                    />
                  </div>

                  {/* Expanded Details */}
                  {isExpanded && (
                    <div
                      style={{
                        padding: '0 1.5rem 1.25rem 1.5rem',
                        borderTop: '1px solid rgba(255,255,255,0.06)',
                        animation: 'fadeIn 0.25s ease-out',
                      }}
                    >
                      <div style={{
                        display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                        gap: '1rem', padding: '1rem 0',
                      }}>
                        <DetailItem icon={Mail} label="Email" value={farmer.email || 'N/A'} />
                        <DetailItem icon={Phone} label="Phone" value={farmer.phone || 'N/A'} />
                        <DetailItem icon={MapPin} label="Warehouse" value={farmer.nearest_warehouse_location || 'N/A'} />
                        <DetailItem icon={TrendingUp} label="Farm Size" value={farmer.farm_size ? `${farmer.farm_size} acres` : 'N/A'} />
                        <DetailItem icon={Package} label="Products Listed" value={farmer.total_products} />
                        <DetailItem icon={Calendar} label="Joined" value={farmer.created_at ? new Date(farmer.created_at).toLocaleDateString('en-IN') : 'N/A'} />
                      </div>

                      {/* Action Buttons */}
                      <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.75rem', flexWrap: 'wrap' }}>
                        {!isVerified && (
                          <button
                            className="btn btn-primary"
                            disabled={actionLoading === farmer.farmer_id}
                            onClick={e => { e.stopPropagation(); handleVerify(farmer.farmer_id, 'VERIFY'); }}
                            style={{ display: 'flex', gap: '0.4rem', alignItems: 'center', padding: '0.6rem 1.25rem' }}
                          >
                            <CheckCircle size={16} />
                            {actionLoading === farmer.farmer_id ? 'Processing...' : 'Verify Farmer'}
                          </button>
                        )}
                        {!isRejected && (
                          <button
                            className="btn"
                            disabled={actionLoading === farmer.farmer_id}
                            onClick={e => { e.stopPropagation(); handleVerify(farmer.farmer_id, 'REJECT'); }}
                            style={{
                              display: 'flex', gap: '0.4rem', alignItems: 'center',
                              padding: '0.6rem 1.25rem',
                              background: 'rgba(239,68,68,0.1)', color: 'var(--color-danger)',
                              border: '1px solid rgba(239,68,68,0.3)',
                            }}
                          >
                            <XCircle size={16} />
                            {actionLoading === farmer.farmer_id ? 'Processing...' : 'Reject'}
                          </button>
                        )}
                        {isVerified && (
                          <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                            <CheckCircle size={14} color="var(--color-brand)" /> Farmer is verified and can list products
                          </span>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};


/* ── Small helper component for expanded details ── */
const DetailItem = ({ icon: Icon, label, value }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
    <Icon size={15} color="var(--text-muted)" />
    <div>
      <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</p>
      <p style={{ fontSize: '0.9rem', fontWeight: 500 }}>{value}</p>
    </div>
  </div>
);


export default AdminDashboard;
