import React, { useState, useEffect } from 'react';
import api from '../api';
import { Sprout, DollarSign, Package, Calendar } from 'lucide-react';

const FarmerDashboard = () => {
  const [profile, setProfile] = useState(null);
  const [products, setProducts] = useState([]);
  const [ordersSummary, setOrdersSummary] = useState(null);
  const [activeTab, setActiveTab] = useState('inventory');
  
  const [newProduct, setNewProduct] = useState({
    name: '', category: 'Vegetable', unit: 'kg', price: '', stock_qty: '', description: ''
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [profRes, prodRes, summRes] = await Promise.all([
        api.get('/farmers/profile'),
        api.get('/farmers/products'),
        api.get('/farmers/orders-summary')
      ]);
      setProfile(profRes.data);
      setProducts(prodRes.data);
      setOrdersSummary(summRes.data);
    } catch (error) {
      console.error('Data fetch error:', error);
    }
  };

  const handleAddProduct = async (e) => {
    e.preventDefault();
    try {
      await api.post('/farmers/products', {
        ...newProduct,
        price: parseFloat(newProduct.price),
        stock_qty: parseInt(newProduct.stock_qty, 10)
      });
      alert('Product added successfully');
      setNewProduct({ name: '', category: 'Vegetable', unit: 'kg', price: '', stock_qty: '', description: '' });
      fetchData();
    } catch (error) {
      alert('Error adding product: ' + (error.response?.data?.detail || error.message));
    }
  };

  if (!profile) return <div style={{ textAlign: 'center', padding: '4rem' }}>Loading Dashboard...</div>;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h1 style={{ marginBottom: '0.25rem' }}>Welcome, {profile.farmer_name}</h1>
          <p style={{ color: 'var(--text-secondary)' }}>Status: <span style={{ color: profile.verified ? 'var(--color-brand)' : 'var(--color-accent)', fontWeight: 600 }}>{profile.verification_status}</span></p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '3rem' }}>
        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(16,185,129,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <DollarSign color="var(--color-brand)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Total Revenue</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>₹{ordersSummary?.total_revenue || 0}</h3>
          </div>
        </div>
        
        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(52,211,153,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <Package color="var(--color-brand-light)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Total Orders</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>{ordersSummary?.total_orders || 0}</h3>
          </div>
        </div>

        <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
          <div style={{ background: 'rgba(245,158,11,0.1)', padding: '1rem', borderRadius: '50%' }}>
            <Sprout color="var(--color-accent)" size={28} />
          </div>
          <div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.25rem' }}>Active Products</p>
            <h3 style={{ fontSize: '1.5rem', margin: 0 }}>{products.filter(p => p.status === 'AVAILABLE').length}</h3>
          </div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '2rem', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: '2rem' }}>
        <button 
          onClick={() => setActiveTab('inventory')}
          style={{ background: 'none', border: 'none', color: activeTab === 'inventory' ? 'var(--color-brand-light)' : 'var(--text-secondary)', fontSize: '1.1rem', fontWeight: 600, padding: '0 0 1rem 0', borderBottom: activeTab === 'inventory' ? '2px solid var(--color-brand-light)' : '2px solid transparent', cursor: 'pointer', transition: 'all 0.2s' }}
        >
          My Inventory
        </button>
        <button 
          onClick={() => setActiveTab('add')}
          style={{ background: 'none', border: 'none', color: activeTab === 'add' ? 'var(--color-brand-light)' : 'var(--text-secondary)', fontSize: '1.1rem', fontWeight: 600, padding: '0 0 1rem 0', borderBottom: activeTab === 'add' ? '2px solid var(--color-brand-light)' : '2px solid transparent', cursor: 'pointer', transition: 'all 0.2s' }}
        >
          Add Product
        </button>
      </div>

      {activeTab === 'inventory' && (
        <div style={{ background: 'var(--bg-secondary)', borderRadius: 'var(--radius-lg)', overflow: 'hidden' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ background: 'rgba(0,0,0,0.2)' }}>
                <th style={{ padding: '1rem 1.5rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Product</th>
                <th style={{ padding: '1rem 1.5rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Category</th>
                <th style={{ padding: '1rem 1.5rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Price</th>
                <th style={{ padding: '1rem 1.5rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Stock</th>
                <th style={{ padding: '1rem 1.5rem', fontWeight: 600, color: 'var(--text-secondary)' }}>Status</th>
              </tr>
            </thead>
            <tbody>
              {products.length > 0 ? products.map((p, i) => (
                <tr key={p.product_id} style={{ borderTop: '1px solid rgba(255,255,255,0.05)' }}>
                  <td style={{ padding: '1rem 1.5rem' }}>{p.name}</td>
                  <td style={{ padding: '1rem 1.5rem' }}><span className="badge badge-success" style={{ background: 'rgba(255,255,255,0.1)', color: 'var(--text-primary)' }}>{p.category}</span></td>
                  <td style={{ padding: '1rem 1.5rem', fontWeight: 500, color: 'var(--color-brand-light)' }}>₹{p.price}/{p.unit}</td>
                  <td style={{ padding: '1rem 1.5rem' }}>{p.stock_qty}</td>
                  <td style={{ padding: '1rem 1.5rem' }}>
                    <span className={`badge ${p.status === 'AVAILABLE' ? 'badge-success' : 'badge-warning'}`}>{p.status}</span>
                  </td>
                </tr>
              )) : (
                <tr><td colSpan="5" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>No products listed yet.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'add' && (
        <div className="glass-card" style={{ padding: '2rem', maxWidth: '600px', margin: '0 auto' }}>
          <h2 style={{ marginBottom: '1.5rem' }}>List New Produce</h2>
          <form onSubmit={handleAddProduct}>
            <div className="input-group">
              <label>Produce Name</label>
              <input required type="text" className="input-field" value={newProduct.name} onChange={e => setNewProduct({...newProduct, name: e.target.value})} placeholder="E.g. Organic Tomatoes" />
            </div>
            
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="input-group">
                <label>Category</label>
                <select className="input-field" style={{ appearance: 'none' }} value={newProduct.category} onChange={e => setNewProduct({...newProduct, category: e.target.value})}>
                  <option value="Vegetable">Vegetable</option>
                  <option value="Fruit">Fruit</option>
                  <option value="Grain">Grain</option>
                  <option value="Dairy">Dairy</option>
                  <option value="Leafy">Leafy Green</option>
                </select>
              </div>
              <div className="input-group">
                <label>Unit (e.g., kg, dozen)</label>
                <select className="input-field" style={{ appearance: 'none' }} value={newProduct.unit} onChange={e => setNewProduct({...newProduct, unit: e.target.value})}>
                  <option value="kg">kg (Kilogram)</option>
                  <option value="g">g (Gram)</option>
                  <option value="ltr">ltr (Liter)</option>
                  <option value="dozen">dozen</option>
                  <option value="piece">piece</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="input-group">
                <label>Price per Unit (₹)</label>
                <input required type="number" step="0.01" min="0" className="input-field" value={newProduct.price} onChange={e => setNewProduct({...newProduct, price: e.target.value})} placeholder="0.00" />
              </div>
              <div className="input-group">
                <label>Available Stock</label>
                <input required type="number" min="0" className="input-field" value={newProduct.stock_qty} onChange={e => setNewProduct({...newProduct, stock_qty: e.target.value})} placeholder="100" />
              </div>
            </div>

            <div className="input-group">
              <label>Description (Optional)</label>
              <textarea className="input-field" rows="3" value={newProduct.description} onChange={e => setNewProduct({...newProduct, description: e.target.value})} placeholder="Describe your harvesting process, quality, etc."></textarea>
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '1rem', padding: '0.75rem' }}>Add Product to Marketplace</button>
          </form>
        </div>
      )}
    </div>
  );
};

export default FarmerDashboard;
