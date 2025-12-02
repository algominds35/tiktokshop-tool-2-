from datetime import datetime
from app import db


class User(db.Model):
    """User model for storing user authentication data"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    
    # TikTok Shop data
    tiktok_user_id = db.Column(db.String(255), unique=True, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    shops = db.relationship('Shop', backref='user', lazy=True, cascade='all, delete-orphan')
    subscription = db.relationship('Subscription', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'tiktok_user_id': self.tiktok_user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'has_active_subscription': self.subscription and self.subscription.is_active if self.subscription else False
        }

