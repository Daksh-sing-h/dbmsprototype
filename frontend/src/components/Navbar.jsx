import React, { useContext } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { ShoppingCart, User, LogOut, Package, Home, Shield } from 'lucide-react';

const Navbar = () => {
  const { user, logout } = useContext(AuthContext);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <nav style={{ padding: '1rem 0', marginBottom: '2rem', borderBottom: '1px solid rgba(255,255,255,0.1)', background: 'var(--bg-primary)' }}>
      <div className="container" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', textDecoration: 'none', color: 'var(--text-primary)' }}>
          <Package color="var(--color-brand)" size={28} />
          <span style={{ fontSize: '1.25rem', fontWeight: 700, letterSpacing: '0.025em' }}>
            Farm<span style={{ color: 'var(--color-brand)' }}>2</span>Table
          </span>
        </Link>

        <div style={{ display: 'flex', gap: '1.5rem', alignItems: 'center' }}>
          <Link to="/products" style={{ color: 'var(--text-secondary)', textDecoration: 'none', fontWeight: 500 }}>
            Marketplace
          </Link>

          {user ? (
            <>
              {user.role === 'CONSUMER' && (
                <>
                  <Link to="/cart" style={{ color: 'var(--text-secondary)', position: 'relative' }}>
                    <ShoppingCart size={22} />
                  </Link>
                  <Link to="/consumer-dashboard" style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}>
                    Dashboard
                  </Link>
                </>
              )}
              
              {user.role === 'FARMER' && (
                <Link to="/farmer-dashboard" style={{ color: 'var(--text-secondary)', textDecoration: 'none' }}>
                  Dashboard
                </Link>
              )}

              {user.role === 'ADMIN' && (
                <Link to="/admin" style={{ color: 'var(--color-accent)', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '0.35rem', fontWeight: 600 }}>
                  <Shield size={18} /> Admin Portal
                </Link>
              )}

              <Link to="/profile" style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.35rem', textDecoration: 'none' }}>
                <User size={18} /> Profile
              </Link>

              <button onClick={handleLogout} className="btn btn-outline" style={{ padding: '0.4rem 0.8rem', display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
                <LogOut size={16} /> Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-outline">Log in</Link>
              <Link to="/login" className="btn btn-primary">Sign up</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
