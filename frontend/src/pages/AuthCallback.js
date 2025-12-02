import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { tiktokService } from '../services/tiktokService';
import api from '../services/api';

const AuthCallback = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { login } = useAuth();
  const [error, setError] = useState(null);
  const [status, setStatus] = useState('Processing...');

  useEffect(() => {
    const handleCallback = async () => {
      const code = searchParams.get('code');
      const errorParam = searchParams.get('error');

      if (errorParam) {
        setError('Authorization failed. Please try again.');
        setTimeout(() => navigate('/'), 3000);
        return;
      }

      if (!code) {
        setError('No authorization code received.');
        setTimeout(() => navigate('/'), 3000);
        return;
      }

      try {
        setStatus('Exchanging authorization code...');
        
        // First, exchange code for token without user_id (will create new user)
        const callbackResult = await tiktokService.handleCallback(code, null);
        
        if (!callbackResult.success) {
          throw new Error(callbackResult.error || 'Failed to connect TikTok Shop');
        }

        setStatus('Creating your account...');
        
        // Create user session with TikTok user ID
        const sessionResponse = await api.post('/auth/session', {
          tiktok_user_id: callbackResult.tiktok_user_id
        });

        const { token, user } = sessionResponse.data;

        // Update the shop connection with the new user_id
        if (callbackResult.shop && user.id) {
          setStatus('Linking your shop...');
          await tiktokService.handleCallback(code, user.id);
        }

        setStatus('Syncing your data...');
        
        // Login the user
        login(token, user);

        setStatus('Success! Redirecting to dashboard...');
        
        // Redirect to dashboard
        setTimeout(() => navigate('/dashboard'), 1000);

      } catch (err) {
        console.error('Callback error:', err);
        setError(err.response?.data?.error || err.message || 'An error occurred');
        setTimeout(() => navigate('/'), 3000);
      }
    };

    handleCallback();
  }, [searchParams, navigate, login]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full bg-white rounded-lg shadow-lg p-8">
        {error ? (
          <div className="text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Connection Failed</h2>
            <p className="text-gray-600 mb-4">{error}</p>
            <p className="text-sm text-gray-500">Redirecting to homepage...</p>
          </div>
        ) : (
          <div className="text-center">
            <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="animate-spin h-8 w-8 text-primary-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Connecting Your Shop</h2>
            <p className="text-gray-600">{status}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default AuthCallback;

