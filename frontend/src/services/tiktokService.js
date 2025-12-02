import api from './api';

export const tiktokService = {
  // Get TikTok OAuth URL
  getAuthUrl: async (state) => {
    const response = await api.get('/tiktok/auth-url', {
      params: { state }
    });
    return response.data;
  },

  // Handle OAuth callback
  handleCallback: async (code, userId) => {
    const response = await api.post('/tiktok/callback', {
      code,
      user_id: userId
    });
    return response.data;
  },

  // Get connected shops
  getShops: async () => {
    const response = await api.get('/tiktok/shops');
    return response.data;
  },

  // Sync shop data
  syncShop: async (shopId) => {
    const response = await api.post(`/tiktok/sync/${shopId}`);
    return response.data;
  },

  // Disconnect shop
  disconnectShop: async (shopId) => {
    const response = await api.post(`/tiktok/disconnect/${shopId}`);
    return response.data;
  }
};

