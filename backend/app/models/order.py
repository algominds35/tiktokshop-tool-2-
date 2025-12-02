from datetime import datetime
from app import db


class Order(db.Model):
    """Order model for storing TikTok Shop order data"""
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(db.Integer, db.ForeignKey('shops.id'), nullable=False)
    
    # TikTok order identifiers
    order_id = db.Column(db.String(255), unique=True, nullable=False)
    order_line_item_id = db.Column(db.String(255), nullable=True)
    
    # Order details
    product_name = db.Column(db.String(500), nullable=True)
    product_id = db.Column(db.String(255), nullable=True)
    sku_id = db.Column(db.String(255), nullable=True)
    quantity = db.Column(db.Integer, default=1)
    
    # Financial data (in cents to avoid floating point issues)
    gross_revenue_cents = db.Column(db.Integer, default=0)  # Total customer paid
    platform_fee_cents = db.Column(db.Integer, default=0)   # TikTok commission
    payment_fee_cents = db.Column(db.Integer, default=0)    # Payment processing fee
    shipping_fee_cents = db.Column(db.Integer, default=0)   # Shipping cost
    creator_commission_cents = db.Column(db.Integer, default=0)  # Affiliate commission
    refund_amount_cents = db.Column(db.Integer, default=0)  # Refund amount
    other_fees_cents = db.Column(db.Integer, default=0)     # Other fees
    net_payout_cents = db.Column(db.Integer, default=0)     # What seller receives
    
    # Order status
    order_status = db.Column(db.String(50), nullable=True)  # COMPLETED, CANCELLED, etc.
    is_refunded = db.Column(db.Boolean, default=False)
    
    # Dates
    order_date = db.Column(db.DateTime, nullable=True)
    settlement_date = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def calculate_profit_cents(self):
        """Calculate net profit in cents"""
        return (
            self.gross_revenue_cents 
            - self.platform_fee_cents 
            - self.payment_fee_cents 
            - self.shipping_fee_cents 
            - self.creator_commission_cents 
            - self.refund_amount_cents
            - self.other_fees_cents
        )
    
    def calculate_profit_margin(self):
        """Calculate profit margin as percentage"""
        if self.gross_revenue_cents == 0:
            return 0
        profit = self.calculate_profit_cents()
        return round((profit / self.gross_revenue_cents) * 100, 2)
    
    def to_dict(self):
        profit_cents = self.calculate_profit_cents()
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_name': self.product_name,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'gross_revenue': self.gross_revenue_cents / 100,
            'platform_fee': self.platform_fee_cents / 100,
            'payment_fee': self.payment_fee_cents / 100,
            'shipping_fee': self.shipping_fee_cents / 100,
            'creator_commission': self.creator_commission_cents / 100,
            'refund_amount': self.refund_amount_cents / 100,
            'other_fees': self.other_fees_cents / 100,
            'net_payout': self.net_payout_cents / 100,
            'profit': profit_cents / 100,
            'profit_margin': self.calculate_profit_margin(),
            'order_status': self.order_status,
            'is_refunded': self.is_refunded,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'settlement_date': self.settlement_date.isoformat() if self.settlement_date else None
        }

