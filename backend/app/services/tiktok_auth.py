import hashlib
import hmac
import time
import requests
from flask import current_app
from urllib.parse import urlencode


class TikTokAuthService:
    """Service for TikTok Shop OAuth authentication"""
    
    @staticmethod
    def generate_authorization_url(state=None):
        """Generate TikTok Shop OAuth authorization URL"""
        app_key = current_app.config['TIKTOK_APP_KEY']
        redirect_uri = current_app.config['TIKTOK_REDIRECT_URI']
        
        params = {
            'app_key': app_key,
            'state': state or 'random_state_' + str(int(time.time())),
        }
        
        auth_url = f"{current_app.config['TIKTOK_AUTH_URL']}?{urlencode(params)}"
        return auth_url
    
    @staticmethod
    def generate_signature(path, params, body=''):
        """Generate HMAC-SHA256 signature for TikTok API request"""
        app_secret = current_app.config['TIKTOK_APP_SECRET']
        
        # Sort parameters
        sorted_params = sorted(params.items())
        
        # Build string to sign
        param_str = ''.join([f'{k}{v}' for k, v in sorted_params])
        sign_str = f"{path}{param_str}{body}"
        
        # Generate HMAC-SHA256 signature
        signature = hmac.new(
            app_secret.encode('utf-8'),
            sign_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    @staticmethod
    def exchange_code_for_token(auth_code):
        """Exchange authorization code for access token"""
        app_key = current_app.config['TIKTOK_APP_KEY']
        app_secret = current_app.config['TIKTOK_APP_SECRET']
        
        path = '/api/token/get'
        timestamp = int(time.time())
        
        params = {
            'app_key': app_key,
            'app_secret': app_secret,
            'auth_code': auth_code,
            'grant_type': 'authorized_code',
            'timestamp': timestamp
        }
        
        # Generate signature
        signature = TikTokAuthService.generate_signature(path, params)
        params['sign'] = signature
        
        url = f"{current_app.config['TIKTOK_API_BASE_URL']}{path}"
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') == 0:
                return {
                    'success': True,
                    'data': data.get('data', {})
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Failed to exchange token')
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def refresh_access_token(refresh_token):
        """Refresh access token using refresh token"""
        app_key = current_app.config['TIKTOK_APP_KEY']
        app_secret = current_app.config['TIKTOK_APP_SECRET']
        
        path = '/api/token/refresh'
        timestamp = int(time.time())
        
        params = {
            'app_key': app_key,
            'app_secret': app_secret,
            'refresh_token': refresh_token,
            'grant_type': 'refresh_token',
            'timestamp': timestamp
        }
        
        signature = TikTokAuthService.generate_signature(path, params)
        params['sign'] = signature
        
        url = f"{current_app.config['TIKTOK_API_BASE_URL']}{path}"
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') == 0:
                return {
                    'success': True,
                    'data': data.get('data', {})
                }
            else:
                return {
                    'success': False,
                    'error': data.get('message', 'Failed to refresh token')
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

