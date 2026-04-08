import React, { useState, useEffect, useContext } from 'react';
import api from '../api';
import ProductCard from '../components/ProductCard';
import { Search, Filter, MapPin } from 'lucide-react';
import { AuthContext } from '../context/AuthContext';

const Products = () => {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [userCity, setUserCity] = useState(null);
  const { user } = useContext(AuthContext);
  const [filters, setFilters] = useState({
    search: '',
    category: '',
  });

  useEffect(() => {
    fetchProducts();
    fetchCategories();
    if (user) fetchUserCity();
  }, [filters.category]);

  const fetchUserCity = async () => {
    try {
      const res = await api.get('/users/me/address');
      if (res.data?.city) setUserCity(res.data.city);
    } catch (error) {
      // User may not have an address set
    }
  };

  const fetchProducts = async () => {
    try {
      let url = '/products/?';
      if (filters.search) url += `search=${filters.search}&`;
      if (filters.category) url += `category=${filters.category}&`;
      
      const res = await api.get(url);
      setProducts(res.data);
    } catch (error) {
      console.error('Error fetching products:', error);
    }
  };

  const fetchCategories = async () => {
    try {
      const res = await api.get('/products/categories');
      setCategories(res.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchProducts();
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.25rem' }}>
            <h1 style={{ margin: 0 }}>Fresh Produce Marketplace</h1>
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
              {products.length} {products.length === 1 ? 'product' : 'products'} available
            </span>
          </div>
          <p style={{ color: 'var(--text-secondary)' }}>
            {userCity ? (
              <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <MapPin size={16} /> Showing farmers from <strong>{userCity}</strong>
              </span>
            ) : (
              'Direct from verified local farmers.'
            )}
          </p>
        </div>
        
        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '1rem', flex: 1, maxWidth: '500px' }}>
          <div style={{ position: 'relative', flex: 1 }}>
            <Search style={{ position: 'absolute', left: '1rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} size={20} />
            <input 
              type="text" 
              placeholder="Search products, vegetables, fruits..." 
              className="input-field" 
              style={{ paddingLeft: '3rem', width: '100%', marginBottom: 0 }}
              value={filters.search}
              onChange={(e) => setFilters({...filters, search: e.target.value})}
            />
          </div>
          <button type="submit" className="btn btn-primary" style={{ padding: '0 1.5rem' }}>Search</button>
        </form>
      </div>

      <div style={{ display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
        {/* Sidebar Filters */}
        <div className="glass-card" style={{ width: '260px', padding: '1.5rem', flexShrink: 0 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.5rem', paddingBottom: '1rem', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
            <Filter size={20} color="var(--color-brand)" />
            <h3 style={{ margin: 0, fontSize: '1.1rem' }}>Filters</h3>
          </div>
          
          <div style={{ marginBottom: '2rem' }}>
            <h4 style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '1rem' }}>Categories</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer' }}>
                <input 
                  type="radio" 
                  name="category" 
                  checked={filters.category === ''} 
                  onChange={() => setFilters({...filters, category: ''})}
                  style={{ accentColor: 'var(--color-brand)', width: '1.2rem', height: '1.2rem' }}
                />
                <span>All Categories</span>
              </label>
              {categories.map(cat => (
                <label key={cat} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer' }}>
                  <input 
                    type="radio" 
                    name="category" 
                    checked={filters.category === cat} 
                    onChange={() => setFilters({...filters, category: cat})}
                    style={{ accentColor: 'var(--color-brand)', width: '1.2rem', height: '1.2rem' }}
                  />
                  <span>{cat}</span>
                </label>
              ))}
            </div>
          </div>
        </div>

        {/* Product Grid */}
        <div style={{ flex: 1 }}>
          <div className="grid-cards">
            {products.length > 0 ? (
              products.map(product => (
                <ProductCard key={product.product_id} product={product} />
              ))
            ) : (
              <div style={{ gridColumn: '1 / -1', padding: '4rem', textAlign: 'center', background: 'var(--bg-secondary)', borderRadius: 'var(--radius-lg)' }}>
                <Package size={48} color="var(--text-muted)" style={{ margin: '0 auto 1rem auto' }} />
                <h3 style={{ marginBottom: '0.5rem' }}>No products found</h3>
                <p style={{ color: 'var(--text-secondary)' }}>Try adjusting your search or filters to find what you're looking for.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

import { Package } from 'lucide-react';
export default Products;
