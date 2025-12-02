import api from './api';

export const stripeService = {
  // Create checkout session
  createCheckoutSession: async (successUrl, cancelUrl) => {
    const response = await api.post('/stripe/create-checkout-session', {
      success_url: successUrl,
      cancel_url: cancelUrl
    });
    return response.data;
  },

  // Create customer portal session
  createPortalSession: async (returnUrl) => {
    const response = await api.post('/stripe/create-portal-session', {
      return_url: returnUrl
    });
    return response.data;
  },

  // Get subscription status
  getSubscriptionStatus: async () => {
    const response = await api.get('/stripe/subscription-status');
    return response.data;
  }
};

