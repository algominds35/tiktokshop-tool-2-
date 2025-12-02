import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database (Supabase PostgreSQL)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://localhost/tiktok_tracker'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # TikTok Shop API
    TIKTOK_APP_KEY = os.environ.get('TIKTOK_APP_KEY', '6i9mmliq7f4dn')
    TIKTOK_APP_SECRET = os.environ.get('TIKTOK_APP_SECRET')
    TIKTOK_API_BASE_URL = 'https://open-api.tiktokglobalshop.com'
    TIKTOK_AUTH_URL = 'https://services.tiktokshop.com/open/authorize'
    TIKTOK_REDIRECT_URI = os.environ.get('TIKTOK_REDIRECT_URI', 'http://localhost:3000/auth/callback')
    
    # Stripe
    STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY')
    STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY')
    STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET')
    STRIPE_PRICE_ID = os.environ.get('STRIPE_PRICE_ID')  # $29/month price ID
    
    # Frontend URL
    FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:3000')
    
    # JWT Settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

