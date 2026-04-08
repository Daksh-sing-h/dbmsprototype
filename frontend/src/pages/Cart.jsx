import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { Trash2, ShoppingBag, ArrowRight } from 'lucide-react';

const Cart = () => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      const res = await api.get('/cart/');
      setItems(res.data);
    } catch (error) {
      console.error('Error fetching cart:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateQuantity = async (id, quantity) => {
    if (quantity < 1) return;
    try {
      await api.put(`/cart/${id}`, { quantity });
      fetchCart();
    } catch (error) {
      console.error('Error updating cart:', error);
    }
  };

  const removeItem = async (id) => {
    try {
      await api.delete(`/cart/${id}`);
      fetchCart();
    } catch (error) {
      console.error('Error removing item:', error);
    }
  };

  const checkout = async () => {
    try {
      await api.post('/orders/', {
        payment_method: 'UPI',
        delivery_address_id: 1 // Hardcoded default for demo
      });
      alert('Order placed successfully!');
      navigate('/consumer-dashboard');
    } catch (error) {
      alert('Error placing order: ' + (error.response?.data?.detail || error.message));
    }
  };

  const total = items.reduce((sum, item) => sum + (item.unit_price_snapshot * item.quantity), 0);

  if (loading) return <div style={{ textAlign: 'center', padding: '4rem' }}>Loading cart...</div>;

  return (
    <div>
      <h1 style={{ marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        <ShoppingBag color="var(--color-brand)" /> Your Cart
        <span style={{
          background: 'var(--color-brand, #22c55e)',
          color: '#fff',
          fontSize: '0.85rem',
          fontWeight: 600,
          padding: '0.25rem 0.75rem',
          borderRadius: '999px',
          lineHeight: 1.4,
          whiteSpace: 'nowrap',
        }}>
          {items.length} {items.length === 1 ? 'item' : 'items'}
        </span>
      </h1>

      {items.length === 0 ? (
        <div className="glass-card" style={{ padding: '4rem', textAlign: 'center' }}>
          <ShoppingBag size={48} color="var(--text-muted)" style={{ margin: '0 auto 1rem auto' }} />
          <h3>Your cart is empty</h3>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>Looks like you haven't added any fresh produce yet.</p>
          <button onClick={() => navigate('/products')} className="btn btn-primary">Start Shopping</button>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 350px', gap: '2rem', alignItems: 'flex-start' }}>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {items.map(item => (
              <div key={item.cart_item_id} className="glass-card" style={{ padding: '1.5rem', display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
                <div style={{ width: '100px', height: '100px', background: 'var(--bg-primary)', borderRadius: 'var(--radius-md)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <span style={{ fontSize: '2rem', opacity: 0.3 }}>📦</span>
                </div>
                
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                    <h3 style={{ fontSize: '1.1rem', margin: 0 }}>{item.product_name}</h3>
                    <span style={{ fontWeight: 600 }}>₹{(item.unit_price_snapshot * item.quantity).toFixed(2)}</span>
                  </div>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                    {item.product_category} • ₹{item.unit_price_snapshot} / {item.product_unit}
                  </p>
                  <span style={{
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    color: item.product_stock_qty > 10 ? 'var(--color-brand, #22c55e)' : item.product_stock_qty > 0 ? '#f59e0b' : 'var(--color-danger, #ef4444)',
                    background: item.product_stock_qty > 10 ? 'rgba(34,197,94,0.1)' : item.product_stock_qty > 0 ? 'rgba(245,158,11,0.1)' : 'rgba(239,68,68,0.1)',
                    padding: '0.15rem 0.5rem',
                    borderRadius: '999px',
                    display: 'inline-block',
                    marginBottom: '0.75rem',
                  }}>
                    {item.product_stock_qty > 0 ? `${item.product_stock_qty} available in stock` : 'Out of stock'}
                  </span>
                  
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', background: 'var(--bg-primary)', padding: '0.25rem', borderRadius: 'var(--radius-md)' }}>
                      <button 
                        onClick={() => updateQuantity(item.cart_item_id, item.quantity - 1)}
                        style={{ border: 'none', background: 'none', color: 'var(--text-primary)', width: '28px', height: '28px', cursor: 'pointer' }}
                      >-</button>
                      <span style={{ fontWeight: 500, minWidth: '20px', textAlign: 'center' }}>{item.quantity}</span>
                      <button 
                        onClick={() => updateQuantity(item.cart_item_id, item.quantity + 1)}
                        style={{ border: 'none', background: 'none', color: 'var(--text-primary)', width: '28px', height: '28px', cursor: 'pointer' }}
                      >+</button>
                    </div>
                    
                    <button 
                      onClick={() => removeItem(item.cart_item_id)}
                      style={{ border: 'none', background: 'none', color: 'var(--color-danger)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.25rem', fontSize: '0.9rem' }}
                    >
                      <Trash2 size={16} /> Remove
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="glass-card" style={{ padding: '1.5rem', position: 'sticky', top: '2rem' }}>
            <h3 style={{ marginBottom: '1.5rem', fontSize: '1.25rem', borderBottom: '1px solid rgba(255,255,255,0.1)', paddingBottom: '1rem' }}>Order Summary</h3>
            
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.75rem', color: 'var(--text-secondary)' }}>
              <span>Subtotal</span>
              <span>₹{total.toFixed(2)}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.75rem', color: 'var(--text-secondary)' }}>
              <span>Estimated Delivery</span>
              <span>₹50.00</span>
            </div>
            
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(255,255,255,0.1)', fontWeight: 600, fontSize: '1.25rem' }}>
              <span>Total</span>
              <span style={{ color: 'var(--color-brand-light)' }}>₹{(total + 50).toFixed(2)}</span>
            </div>
            
            <button onClick={checkout} className="btn btn-primary" style={{ width: '100%', marginTop: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem' }}>
              <span>Proceed to Checkout</span>
              <ArrowRight size={20} />
            </button>
          </div>
          
        </div>
      )}
    </div>
  );
};

export default Cart;
