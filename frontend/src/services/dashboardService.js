import api from './api';

export const dashboardService = {
  // Get metrics for a shop
  getMetrics: async (shopId, days = 30) => {
    const response = await api.get(`/dashboard/metrics/${shopId}`, {
      params: { days }
    });
    return response.data;
  },

  // Get product profitability
  getProducts: async (shopId) => {
    const response = await api.get(`/dashboard/products/${shopId}`);
    return response.data;
  },

  // Get overview of all shops
  getOverview: async () => {
    const response = await api.get('/dashboard/overview');
    return response.data;
  }
};

