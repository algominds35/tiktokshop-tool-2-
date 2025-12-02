import stripe
from flask import current_app
from datetime import datetime
from app import db
from app.models.subscription import Subscription


class StripeService:
    """Service for handling Stripe subscription operations"""
    
    @staticmethod
    def initialize():
        """Initialize Stripe with API key"""
        stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    
    @staticmethod
    def create_customer(user, email=None):
        """Create a Stripe customer for a user"""
        StripeService.initialize()
        
        try:
            customer = stripe.Customer.create(
                email=email or user.email,
                metadata={
                    'user_id': user.id,
                    'tiktok_user_id': user.tiktok_user_id or ''
                }
            )
            return customer
        except stripe.error.StripeError as e:
            current_app.logger.error(f"Stripe customer creation failed: {str(e)}")
            return None
    
    @staticmethod
    def create_checkout_session(user, success_url, cancel_url):
        """Create a Stripe Checkout session for subscription"""
        StripeService.initialize()
        
        # Get or create Stripe customer
        subscription = Subscription.query.filter_by(user_id=user.id).first()
        
        if not subscription or not subscription.stripe_customer_id:
            customer = StripeService.create_customer(user)
            if not customer:
                return None
            
            # Create or update subscription record
            if not subscription:
                subscription = Subscription(
                    user_id=user.id,
                    stripe_customer_id=customer.id
                )
                db.session.add(subscription)
            else:
                subscription.stripe_customer_id = customer.id
            
            db.session.commit()
            customer_id = customer.id
        else:
            customer_id = subscription.stripe_customer_id
        
        try:
            # Create checkout session
            session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price': current_app.config['STRIPE_PRICE_ID'],
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    'user_id': user.id
                }
            )
            return session
        except stripe.error.StripeError as e:
            current_app.logger.error(f"Stripe checkout session creation failed: {str(e)}")
            return None
    
    @staticmethod
    def create_portal_session(customer_id, return_url):
        """Create a Stripe Customer Portal session"""
        StripeService.initialize()
        
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            return session
        except stripe.error.StripeError as e:
            current_app.logger.error(f"Stripe portal session creation failed: {str(e)}")
            return None
    
    @staticmethod
    def handle_checkout_completed(session):
        """Handle successful checkout completion"""
        customer_id = session.get('customer')
        subscription_id = session.get('subscription')
        
        # Find subscription by customer_id
        subscription = Subscription.query.filter_by(stripe_customer_id=customer_id).first()
        
        if subscription:
            subscription.stripe_subscription_id = subscription_id
            subscription.status = 'active'
            subscription.is_active = True
            
            # Fetch subscription details from Stripe
            try:
                stripe_sub = stripe.Subscription.retrieve(subscription_id)
                subscription.stripe_price_id = stripe_sub['items']['data'][0]['price']['id']
                subscription.current_period_start = datetime.fromtimestamp(stripe_sub['current_period_start'])
                subscription.current_period_end = datetime.fromtimestamp(stripe_sub['current_period_end'])
            except Exception as e:
                current_app.logger.error(f"Failed to fetch subscription details: {str(e)}")
            
            db.session.commit()
            return True
        
        return False
    
    @staticmethod
    def handle_subscription_updated(subscription_data):
        """Handle subscription update webhook"""
        subscription_id = subscription_data.get('id')
        status = subscription_data.get('status')
        
        subscription = Subscription.query.filter_by(stripe_subscription_id=subscription_id).first()
        
        if subscription:
            subscription.status = status
            subscription.is_active = status == 'active'
            subscription.current_period_start = datetime.fromtimestamp(subscription_data['current_period_start'])
            subscription.current_period_end = datetime.fromtimestamp(subscription_data['current_period_end'])
            db.session.commit()
            return True
        
        return False
    
    @staticmethod
    def handle_subscription_deleted(subscription_data):
        """Handle subscription cancellation webhook"""
        subscription_id = subscription_data.get('id')
        
        subscription = Subscription.query.filter_by(stripe_subscription_id=subscription_id).first()
        
        if subscription:
            subscription.status = 'canceled'
            subscription.is_active = False
            db.session.commit()
            return True
        
        return False

