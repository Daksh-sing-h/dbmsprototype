import React, { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import { ShoppingCart, Star } from 'lucide-react';
import api from '../api';

const ProductCard = ({ product }) => {
  const { user } = useContext(AuthContext);

  const addToCart = async () => {
    try {
      await api.post('/cart/', {
        product_id: product.product_id,
        quantity: 1
      });
      alert('Added to cart!');
    } catch (error) {
      alert('Error adding to cart - ' + (error.response?.data?.detail || error.message));
    }
  };

  return (
    <div className="glass-card" style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', position: 'relative' }}>
      <div style={{ position: 'absolute', top: '1rem', right: '1rem' }}>
        <span className="badge badge-success">{product.category}</span>
      </div>

      <div style={{ height: '180px', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {/* Placeholder image representation */}
        <span style={{ fontSize: '4rem', opacity: 0.2 }}>🥦</span>
      </div>

      <div>
        <h3 style={{ fontSize: '1.25rem', marginBottom: '0.25rem' }}>{product.name}</h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>By {product.farmer_name || 'Farm Partner'}</p>
        {product.location && (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.25rem', marginTop: '0.25rem' }}>
            📍 {product.location}
          </p>
        )}
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', color: 'var(--color-accent)' }}>
        <Star size={16} fill="currentColor" />
        <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{product.rating ? parseFloat(product.rating).toFixed(1) : 'New'}</span>
      </div>

      <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: '0.5rem', marginTop: 'auto' }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.5rem' }}>
          <span style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--color-brand-light)' }}>
            ₹{product.price}
          </span>
          <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>/ {product.unit}</span>
        </div>
        <span style={{
          fontSize: '0.8rem',
          fontWeight: 600,
          color: product.stock_qty > 10 ? 'var(--color-brand, #22c55e)' : product.stock_qty > 0 ? '#f59e0b' : 'var(--color-danger, #ef4444)',
          background: product.stock_qty > 10 ? 'rgba(34,197,94,0.1)' : product.stock_qty > 0 ? 'rgba(245,158,11,0.1)' : 'rgba(239,68,68,0.1)',
          padding: '0.2rem 0.6rem',
          borderRadius: '999px',
          whiteSpace: 'nowrap',
        }}>
          {product.stock_qty > 0 ? `${product.stock_qty} in stock` : 'Out of stock'}
        </span>
      </div>

      {user?.role === 'CONSUMER' && (
        <button onClick={addToCart} className="btn btn-primary" style={{ width: '100%', marginTop: '0.5rem', display: 'flex', gap: '0.5rem' }}>
          <ShoppingCart size={18} /> Add to Cart
        </button>
      )}
    </div>
  );
};

export default ProductCard;
