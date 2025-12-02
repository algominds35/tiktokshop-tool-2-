import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { tiktokService } from '../services/tiktokService';

const LandingPage = () => {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard');
    }
  }, [isAuthenticated, navigate]);

  const handleConnectTikTok = async () => {
    setLoading(true);
    try {
      const { auth_url } = await tiktokService.getAuthUrl('connect_state');
      window.location.href = auth_url;
    } catch (error) {
      console.error('Failed to get auth URL:', error);
      alert('Failed to connect to TikTok Shop. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-pink-50">
      {/* Header */}
      <nav className="container mx-auto px-6 py-6">
        <div className="flex justify-between items-center">
          <h1 className="text-2xl font-bold text-primary-600">
            TikTok Profit Tracker
          </h1>
          <button
            onClick={() => navigate('/pricing')}
            className="text-gray-600 hover:text-gray-900 font-medium"
          >
            Pricing
          </button>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="container mx-auto px-6 py-20">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            Know Your <span className="text-primary-600">Real Profit</span>
            <br />
            After ALL TikTok Fees
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Stop guessing. TikTok Shop sellers waste 4+ hours in Excel trying to calculate their 
            real profit. We do it in 30 seconds - showing you exactly what you earn after platform fees, 
            commissions, refunds, and shipping.
          </p>
          
          <button
            onClick={handleConnectTikTok}
            disabled={loading}
            className="inline-flex items-center px-8 py-4 bg-primary-600 text-white text-lg font-semibold rounded-lg hover:bg-primary-700 transition-colors shadow-lg hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Connecting...
              </>
            ) : (
              <>
                🎯 Connect TikTok Shop
              </>
            )}
          </button>
          
          <p className="mt-4 text-sm text-gray-500">
            Free to connect • Only $29/month after
          </p>
        </div>

        {/* Features Grid */}
        <div className="mt-24 grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          <div className="bg-white rounded-xl p-8 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4">
              <span className="text-2xl">💰</span>
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Real Profit Calculation
            </h3>
            <p className="text-gray-600">
              See your actual profit after platform fees, payment processing, shipping, 
              creator commissions, and refunds
            </p>
          </div>

          <div className="bg-white rounded-xl p-8 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
              <span className="text-2xl">📊</span>
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Product Analytics
            </h3>
            <p className="text-gray-600">
              Discover which products are actually profitable and which are 
              draining your margins
            </p>
          </div>

          <div className="bg-white rounded-xl p-8 shadow-sm hover:shadow-md transition-shadow">
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
              <span className="text-2xl">⚡</span>
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              30-Second Setup
            </h3>
            <p className="text-gray-600">
              Connect your TikTok Shop with one click. Your complete profit 
              breakdown appears instantly
            </p>
          </div>
        </div>

        {/* Problem/Solution Section */}
        <div className="mt-24 max-w-4xl mx-auto">
          <div className="bg-red-50 border border-red-200 rounded-xl p-8 mb-8">
            <h3 className="text-2xl font-bold text-red-900 mb-4">
              The Problem
            </h3>
            <ul className="space-y-3 text-red-800">
              <li className="flex items-start">
                <span className="mr-2">❌</span>
                <span>TikTok's payout report doesn't show your real revenue or itemized fees</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">❌</span>
                <span>You spend 4+ hours in Excel trying to reconcile orders with payouts</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">❌</span>
                <span>You can't tell which products are profitable vs. losing money</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">❌</span>
                <span>Hidden fees eat into margins and you don't know where money is going</span>
              </li>
            </ul>
          </div>

          <div className="bg-green-50 border border-green-200 rounded-xl p-8">
            <h3 className="text-2xl font-bold text-green-900 mb-4">
              The Solution
            </h3>
            <ul className="space-y-3 text-green-800">
              <li className="flex items-start">
                <span className="mr-2">✅</span>
                <span>Instant profit breakdown showing gross revenue, all fees, and net profit</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">✅</span>
                <span>Clean dashboard with 4 key metrics (revenue, fees, profit, commissions)</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">✅</span>
                <span>Product-level profitability table showing which items make money</span>
              </li>
              <li className="flex items-start">
                <span className="mr-2">✅</span>
                <span>Complete fee breakdown (platform, payment, shipping, creator)</span>
              </li>
            </ul>
          </div>
        </div>

        {/* CTA Section */}
        <div className="mt-24 text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Ready to See Your Real Profit?
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Join hundreds of TikTok Shop sellers who know exactly where their money goes
          </p>
          <button
            onClick={handleConnectTikTok}
            disabled={loading}
            className="inline-flex items-center px-8 py-4 bg-primary-600 text-white text-lg font-semibold rounded-lg hover:bg-primary-700 transition-colors shadow-lg hover:shadow-xl disabled:opacity-50"
          >
            {loading ? 'Connecting...' : '🚀 Get Started Free'}
          </button>
        </div>
      </div>

      {/* Footer */}
      <footer className="container mx-auto px-6 py-8 mt-20 border-t border-gray-200">
        <div className="text-center text-gray-600">
          <p>&copy; 2024 TikTok Profit Tracker. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;

