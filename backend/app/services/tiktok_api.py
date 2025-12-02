import time
import requests
from flask import current_app
from app.services.tiktok_auth import TikTokAuthService


class TikTokAPIService:
    """Service for interacting with TikTok Shop API"""
    
    def __init__(self, shop):
        self.shop = shop
        self.access_token = shop.access_token
        self.app_key = current_app.config['TIKTOK_APP_KEY']
    
    def _make_request(self, path, params=None, method='GET', body=None):
        """Make authenticated request to TikTok API"""
        if params is None:
            params = {}
        
        timestamp = int(time.time())
        params.update({
            'app_key': self.app_key,
            'timestamp': timestamp,
            'access_token': self.access_token,
            'shop_cipher': self.shop.shop_cipher or '',
        })
        
        # Generate signature
        signature = TikTokAuthService.generate_signature(path, params, body or '')
        params['sign'] = signature
        
        url = f"{current_app.config['TIKTOK_API_BASE_URL']}{path}"
        
        try:
            if method == 'GET':
                response = requests.get(url, params=params, timeout=30)
            else:
                response = requests.post(url, params=params, json=body, timeout=30)
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            current_app.logger.error(f"TikTok API error: {str(e)}")
            return {'code': -1, 'message': str(e)}
    
    def get_orders(self, start_time=None, end_time=None, page_size=50):
        """
        Fetch orders from TikTok Shop
        
        Args:
            start_time: Unix timestamp for start of date range
            end_time: Unix timestamp for end of date range
            page_size: Number of orders per page (max 50)
        """
        path = '/order/202309/orders'
        
        # Default to last 90 days if not specified
        if end_time is None:
            end_time = int(time.time())
        if start_time is None:
            start_time = end_time - (90 * 24 * 60 * 60)  # 90 days ago
        
        all_orders = []
        page_token = None
        
        while True:
            params = {
                'page_size': page_size,
                'sort_type': 1,  # Sort by create time
                'sort_order': 1,  # Ascending
                'create_time_ge': start_time,
                'create_time_lt': end_time,
            }
            
            if page_token:
                params['page_token'] = page_token
            
            result = self._make_request(path, params)
            
            if result.get('code') != 0:
                current_app.logger.error(f"Failed to fetch orders: {result.get('message')}")
                break
            
            data = result.get('data', {})
            orders = data.get('orders', [])
            all_orders.extend(orders)
            
            # Check if there are more pages
            page_token = data.get('next_page_token')
            if not page_token or not data.get('more'):
                break
        
        return all_orders
    
    def get_order_detail(self, order_id):
        """Get detailed information for a specific order"""
        path = '/order/202309/orders/detail'
        
        params = {
            'order_id': order_id
        }
        
        result = self._make_request(path, params)
        
        if result.get('code') == 0:
            return result.get('data', {})
        return None
    
    def get_settlements(self, start_time=None, end_time=None):
        """
        Fetch settlement/finance data from TikTok Shop
        
        This includes detailed fee breakdown
        """
        path = '/finance/202309/settlements'
        
        if end_time is None:
            end_time = int(time.time())
        if start_time is None:
            start_time = end_time - (90 * 24 * 60 * 60)
        
        all_settlements = []
        page_token = None
        
        while True:
            params = {
                'page_size': 50,
                'create_time_ge': start_time,
                'create_time_lt': end_time,
            }
            
            if page_token:
                params['page_token'] = page_token
            
            result = self._make_request(path, params)
            
            if result.get('code') != 0:
                current_app.logger.error(f"Failed to fetch settlements: {result.get('message')}")
                break
            
            data = result.get('data', {})
            settlements = data.get('settlements', [])
            all_settlements.extend(settlements)
            
            page_token = data.get('next_page_token')
            if not page_token or not data.get('more'):
                break
        
        return all_settlements
    
    def get_statement(self, statement_id):
        """Get detailed statement information"""
        path = '/finance/202309/statements'
        
        params = {
            'statement_id': statement_id
        }
        
        result = self._make_request(path, params)
        
        if result.get('code') == 0:
            return result.get('data', {})
        return None

