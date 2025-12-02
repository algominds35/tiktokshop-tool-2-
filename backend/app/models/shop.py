from datetime import datetime
from app import db


class Shop(db.Model):
    """TikTok Shop model for storing shop connection data"""
    __tablename__ = 'shops'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # TikTok Shop credentials
    shop_id = db.Column(db.String(255), unique=True, nullable=False)
    shop_name = db.Column(db.String(255), nullable=True)
    shop_cipher = db.Column(db.String(255), nullable=True)
    
    # OAuth tokens
    access_token = db.Column(db.Text, nullable=False)
    refresh_token = db.Column(db.Text, nullable=True)
    token_expires_at = db.Column(db.DateTime, nullable=True)
    
    # Shop region/locale
    region = db.Column(db.String(10), default='US')
    
    # Connection status
    is_connected = db.Column(db.Boolean, default=True)
    last_synced_at = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    orders = db.relationship('Order', backref='shop', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'shop_id': self.shop_id,
            'shop_name': self.shop_name,
            'region': self.region,
            'is_connected': self.is_connected,
            'last_synced_at': self.last_synced_at.isoformat() if self.last_synced_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

