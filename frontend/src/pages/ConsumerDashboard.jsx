import React, { useState, useEffect } from 'react';
import api from '../api';
import { Package, TrendingUp, Heart, Clock, CheckCircle } from 'lucide-react';

const ConsumerDashboard = () => {
  const [orders, setOrders] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [activeTab, setActiveTab] = useState('orders');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [ordRes, favRes, anRes] = await Promise.all([
        api.get('/orders/'),
        api.get('/consumers/favorites'),
        api.get('/consumers/analytics')
      ]);
      setOrders(ordRes.data);
      setFavorites(favRes.data);
      if (anRes.data.length > 0) {
        setAnalytics(anRes.data[0]);
      }
    } catch (error) {
      console.error('Data fetch error:', error);
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1>My Dashboard</h1>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '3rem' }}>
        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(16,185,129,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <Package color="var(--color-brand)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Total Orders</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>{analytics?.total_order || orders.length}</h3>
          </div>
        </div>
        
        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(52,211,153,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <TrendingUp color="var(--color-brand-light)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Total Spent</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>₹{parseFloat(analytics?.total_spend || 0).toFixed(0)}</h3>
          </div>
        </div>

        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(245,158,11,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <Heart color="var(--color-accent)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Favorites</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>{favorites.length}</h3>
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '2rem', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: '2rem' }}>
        <button 
          onClick={() => setActiveTab('orders')}
          style={{ background: 'none', border: 'none', color: activeTab === 'orders' ? 'var(--color-brand-light)' : 'var(--text-secondary)', fontSize: '1.1rem', fontWeight: 600, padding: '0 0 1rem 0', borderBottom: activeTab === 'orders' ? '2px solid var(--color-brand-light)' : '2px solid transparent', cursor: 'pointer', transition: 'all 0.2s' }}
        >
          Recent Orders
        </button>
        <button 
          onClick={() => setActiveTab('favorites')}
          style={{ background: 'none', border: 'none', color: activeTab === 'favorites' ? 'var(--color-brand-light)' : 'var(--text-secondary)', fontSize: '1.1rem', fontWeight: 600, padding: '0 0 1rem 0', borderBottom: activeTab === 'favorites' ? '2px solid var(--color-brand-light)' : '2px solid transparent', cursor: 'pointer', transition: 'all 0.2s' }}
        >
          Saved Items
        </button>
      </div>

      {activeTab === 'orders' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {orders.length > 0 ? orders.map(order => (
            <div key={order.order_id} className="glass-card" style={{ padding: '1.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '1.5rem', paddingBottom: '1rem', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                <div>
                  <h3 style={{ fontSize: '1.1rem', marginBottom: '0.25rem' }}>Order #{order.order_id}</h3>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Paid via {order.payment_method}</p>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <span className={`badge ${order.status === 'DELIVERED' ? 'badge-success' : 'badge-warning'}`} style={{ marginBottom: '0.5rem' }}>
                    {order.status === 'DELIVERED' ? <span style={{display:'flex', gap:'0.25rem', alignItems:'center'}}><CheckCircle size={12}/> {order.status}</span> : <span style={{display:'flex', gap:'0.25rem', alignItems:'center'}}><Clock size={12}/> {order.status}</span>}
                  </span>
                  <div style={{ fontWeight: 600, color: 'var(--color-brand-light)' }}>₹{parseFloat(order.order_total).toFixed(2)}</div>
                </div>
              </div>

              <div>
                <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Items</p>
                {order.order_farmers.map(farmer => (
                  <div key={farmer.order_farmer_id} style={{ marginBottom: '1rem' }}>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)', marginBottom: '0.5rem' }}>From: <strong>{farmer.farmer_name}</strong></p>
                    <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                      {farmer.items.map(item => (
                        <li key={item.order_item_id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.95rem', background: 'var(--bg-primary)', padding: '0.75rem 1rem', borderRadius: 'var(--radius-sm)' }}>
                          <span>{item.quantity}x {item.product_name}</span>
                          <span style={{ color: 'var(--text-secondary)' }}>₹{parseFloat(item.line_total).toFixed(2)}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )) : (
            <div style={{ textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>No orders yet.</div>
          )}
        </div>
      )}

      {activeTab === 'favorites' && (
        <div className="grid-cards">
          {favorites.length > 0 ? favorites.map(fav => (
            <div key={fav.favorite_item_id} className="glass-card" style={{ padding: '1.5rem', textAlign: 'center' }}>
              <div style={{ height: '120px', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)', marginBottom: '1rem', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <span style={{ fontSize: '3rem', opacity: 0.2 }}>🛒</span>
              </div>
              <h3 style={{ fontSize: '1.1rem', marginBottom: '0.25rem' }}>{fav.product_name}</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1rem' }}>₹{fav.product_price}</p>
              <button className="btn btn-outline" style={{ width: '100%', fontSize: '0.85rem', padding: '0.4rem' }}>View Product</button>
            </div>
          )) : (
            <div style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '4rem', color: 'var(--text-muted)' }}>No saved items.</div>
          )}
        </div>
      )}
    </div>
  );
};

export default ConsumerDashboard;
