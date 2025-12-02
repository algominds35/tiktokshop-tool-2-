import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Navbar from '../components/Navbar';
import MetricCard from '../components/MetricCard';
import ProductTable from '../components/ProductTable';
import { tiktokService } from '../services/tiktokService';
import { dashboardService } from '../services/dashboardService';
import { stripeService } from '../services/stripeService';

const Dashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [shops, setShops] = useState([]);
  const [selectedShop, setSelectedShop] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [products, setProducts] = useState([]);
  const [subscription, setSubscription] = useState(null);
  const [dateRange, setDateRange] = useState(30);

  useEffect(() => {
    fetchInitialData();
  }, []);

  useEffect(() => {
    if (selectedShop) {
      fetchDashboardData();
    }
  }, [selectedShop, dateRange]);

  const fetchInitialData = async () => {
    setLoading(true);
    try {
      // Fetch shops
      const shopsData = await tiktokService.getShops();
      setShops(shopsData.shops || []);
      
      if (shopsData.shops && shopsData.shops.length > 0) {
        setSelectedShop(shopsData.shops[0]);
      }

      // Fetch subscription status
      const subData = await stripeService.getSubscriptionStatus();
      setSubscription(subData);
      
    } catch (error) {
      console.error('Failed to fetch initial data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchDashboardData = async () => {
    if (!selectedShop) return;

    try {
      // Fetch metrics
      const metricsData = await dashboardService.getMetrics(selectedShop.id, dateRange);
      setMetrics(metricsData.metrics);

      // Fetch products
      const productsData = await dashboardService.getProducts(selectedShop.id);
      setProducts(productsData.products || []);
      
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
      
      // If subscription required error, redirect to pricing
      if (error.response?.status === 403) {
        alert('Active subscription required to view detailed analytics');
        navigate('/pricing');
      }
    }
  };

  const handleSyncShop = async () => {
    if (!selectedShop) return;

    setSyncing(true);
    try {
      await tiktokService.syncShop(selectedShop.id);
      alert('Shop data synced successfully!');
      await fetchDashboardData();
    } catch (error) {
      console.error('Failed to sync shop:', error);
      alert('Failed to sync shop data. Please try again.');
    } finally {
      setSyncing(false);
    }
  };

  const handleSubscribe = async () => {
    try {
      const successUrl = `${window.location.origin}/dashboard?session_id={CHECKOUT_SESSION_ID}`;
      const cancelUrl = `${window.location.origin}/pricing`;
      
      const { checkout_url } = await stripeService.createCheckoutSession(successUrl, cancelUrl);
      window.location.href = checkout_url;
    } catch (error) {
      console.error('Failed to create checkout session:', error);
      alert('Failed to start checkout. Please try again.');
    }
  };

  const handleManageSubscription = async () => {
    try {
      const returnUrl = `${window.location.origin}/dashboard`;
      const { portal_url } = await stripeService.createPortalSession(returnUrl);
      window.location.href = portal_url;
    } catch (error) {
      console.error('Failed to create portal session:', error);
      alert('Failed to open billing portal. Please try again.');
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  // No shops connected
  if (shops.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="container mx-auto px-6 py-20">
          <div className="max-w-2xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              No TikTok Shop Connected
            </h2>
            <p className="text-gray-600 mb-8">
              Connect your TikTok Shop to start tracking your profit
            </p>
            <button
              onClick={() => navigate('/')}
              className="px-6 py-3 bg-primary-600 text-white font-semibold rounded-lg hover:bg-primary-700"
            >
              Connect TikTok Shop
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="container mx-auto px-6 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-gray-600 mt-1">
              {selectedShop?.shop_name || 'Your TikTok Shop'}
            </p>
          </div>

          <div className="flex items-center space-x-4">
            {/* Date Range Selector */}
            <select
              value={dateRange}
              onChange={(e) => setDateRange(Number(e.target.value))}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={60}>Last 60 days</option>
              <option value={90}>Last 90 days</option>
            </select>

            {/* Sync Button */}
            <button
              onClick={handleSyncShop}
              disabled={syncing}
              className="px-4 py-2 bg-white border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-50 disabled:opacity-50"
            >
              {syncing ? 'Syncing...' : '🔄 Sync Data'}
            </button>

            {/* Subscription Button */}
            {subscription?.is_active ? (
              <button
                onClick={handleManageSubscription}
                className="px-4 py-2 bg-gray-100 text-gray-700 font-medium rounded-lg hover:bg-gray-200"
              >
                Manage Billing
              </button>
            ) : (
              <button
                onClick={handleSubscribe}
                className="px-4 py-2 bg-primary-600 text-white font-semibold rounded-lg hover:bg-primary-700"
              >
                Subscribe ($29/mo)
              </button>
            )}
          </div>
        </div>

        {/* Subscription Banner */}
        {!subscription?.is_active && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-8">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <svg className="w-6 h-6 text-yellow-600 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                <div>
                  <p className="font-medium text-yellow-900">
                    Subscribe to unlock detailed analytics
                  </p>
                  <p className="text-sm text-yellow-700">
                    Get complete profit breakdown, product analytics, and more for just $29/month
                  </p>
                </div>
              </div>
              <button
                onClick={handleSubscribe}
                className="ml-4 px-4 py-2 bg-yellow-600 text-white font-medium rounded-lg hover:bg-yellow-700"
              >
                Subscribe Now
              </button>
            </div>
          </div>
        )}

        {/* Metrics Cards */}
        {metrics && subscription?.is_active && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <MetricCard
              title="Gross Revenue"
              value={formatCurrency(metrics.gross_revenue)}
              subtitle={`${metrics.order_count} orders`}
              icon={<span className="text-2xl">💰</span>}
              color="blue"
            />
            <MetricCard
              title="Total Fees"
              value={formatCurrency(metrics.total_fees)}
              subtitle="All platform fees"
              icon={<span className="text-2xl">📊</span>}
              color="red"
            />
            <MetricCard
              title="Net Profit"
              value={formatCurrency(metrics.net_profit)}
              subtitle={`${metrics.profit_margin}% margin`}
              icon={<span className="text-2xl">✅</span>}
              color="green"
            />
            <MetricCard
              title="Creator Commissions"
              value={formatCurrency(metrics.creator_commissions)}
              subtitle="Affiliate payouts"
              icon={<span className="text-2xl">🎯</span>}
              color="yellow"
            />
          </div>
        )}

        {/* Fee Breakdown */}
        {metrics && subscription?.is_active && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Fee Breakdown</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div>
                <p className="text-sm text-gray-600 mb-1">Platform Fees</p>
                <p className="text-xl font-semibold text-gray-900">
                  {formatCurrency(metrics.platform_fees)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Payment Fees</p>
                <p className="text-xl font-semibold text-gray-900">
                  {formatCurrency(metrics.payment_fees)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Shipping Fees</p>
                <p className="text-xl font-semibold text-gray-900">
                  {formatCurrency(metrics.shipping_fees)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600 mb-1">Refunds</p>
                <p className="text-xl font-semibold text-red-600">
                  {formatCurrency(metrics.refunds)}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Product Profitability Table */}
        {subscription?.is_active && (
          <ProductTable products={products} />
        )}
      </div>
    </div>
  );
};

export default Dashboard;

