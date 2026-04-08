import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import ProductCard from '../components/ProductCard';
import { Leaf, Truck, ShieldCheck, Sun } from 'lucide-react';

const Home = () => {
  const [featured, setFeatured] = useState([]);

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        const res = await api.get('/products/');
        setFeatured(res.data.slice(0, 4));
      } catch (error) {
        console.error('Error fetching featured products:', error);
      }
    };
    fetchProducts();
  }, []);

  return (
    <div>
      {/* Hero Section */}
      <section style={{ padding: '4rem 0 6rem 0', textAlign: 'center', position: 'relative', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', top: '-10%', left: '-10%', width: '400px', height: '400px', background: 'var(--color-brand)', filter: 'blur(150px)', opacity: 0.15, borderRadius: '50%' }}></div>
        <div style={{ position: 'absolute', bottom: '-10%', right: '-10%', width: '400px', height: '400px', background: 'var(--color-accent)', filter: 'blur(150px)', opacity: 0.15, borderRadius: '50%' }}></div>
        
        <div style={{ zIndex: 1, position: 'relative' }}>
          <h1 style={{ fontSize: '3.5rem', fontWeight: 800, marginBottom: '1.5rem', lineHeight: 1.1 }}>
            Fresh from the farm,<br />
            <span style={{ color: 'var(--color-brand)' }}>direct to your table.</span>
          </h1>
          <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', maxWidth: '600px', margin: '0 auto 2.5rem auto' }}>
            Bypassing the middlemen. We connect you directly with local farmers for the freshest, organic produce at the best prices.
          </p>
          <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
            <Link to="/products" className="btn btn-primary" style={{ padding: '0.75rem 2rem', fontSize: '1.1rem' }}>Shop Now</Link>
            <Link to="/login" className="btn btn-outline" style={{ padding: '0.75rem 2rem', fontSize: '1.1rem' }}>Join as a Farmer</Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section style={{ marginBottom: '6rem' }}>
        <div className="grid-cards" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))' }}>
          {[
            { icon: <Leaf color="var(--color-brand)" size={32} />, title: '100% Organic', desc: 'Certified organic products from verified farmers.' },
            { icon: <Truck color="var(--color-brand)" size={32} />, title: 'Fast Delivery', desc: 'Direct logistics from farm to your doorstep.' },
            { icon: <ShieldCheck color="var(--color-brand)" size={32} />, title: 'Secure Payments', desc: 'Safe transactions with buyer protection.' },
            { icon: <Sun color="var(--color-brand)" size={32} />, title: 'Fair Prices', desc: 'Farmers get their fair share, you get lower prices.' },
          ].map((feat, i) => (
            <div key={i} className="glass-card" style={{ padding: '2rem', textAlign: 'center' }}>
              <div style={{ background: 'rgba(16,185,129,0.1)', width: '64px', height: '64px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1.5rem auto' }}>
                {feat.icon}
              </div>
              <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>{feat.title}</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>{feat.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Featured Products */}
      <section style={{ marginBottom: '4rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '2rem' }}>
          <div>
            <h2 style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>Featured Harvest</h2>
            <p style={{ color: 'var(--text-secondary)' }}>Freshly picked and ready for delivery.</p>
          </div>
          <Link to="/products" className="btn btn-outline">View All</Link>
        </div>
        
        <div className="grid-cards">
          {featured.map(product => (
            <ProductCard key={product.product_id} product={product} />
          ))}
        </div>
      </section>
    </div>
  );
};

export default Home;
