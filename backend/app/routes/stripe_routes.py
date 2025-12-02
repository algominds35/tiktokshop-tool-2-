from flask import Blueprint, request, jsonify, current_app
import stripe
from app import db
from app.services.stripe_service import StripeService
from app.utils.jwt_utils import token_required

bp = Blueprint('stripe', __name__, url_prefix='/api/stripe')


@bp.route('/create-checkout-session', methods=['POST'])
@token_required
def create_checkout_session(user):
    """Create a Stripe Checkout session for subscription"""
    data = request.json
    success_url = data.get('success_url', f"{current_app.config['FRONTEND_URL']}/dashboard?session_id={{CHECKOUT_SESSION_ID}}")
    cancel_url = data.get('cancel_url', f"{current_app.config['FRONTEND_URL']}/pricing")
    
    session = StripeService.create_checkout_session(user, success_url, cancel_url)
    
    if not session:
        return jsonify({'error': 'Failed to create checkout session'}), 500
    
    return jsonify({
        'checkout_url': session.url,
        'session_id': session.id
    }), 200


@bp.route('/create-portal-session', methods=['POST'])
@token_required
def create_portal_session(user):
    """Create a Stripe Customer Portal session"""
    if not user.subscription or not user.subscription.stripe_customer_id:
        return jsonify({'error': 'No subscription found'}), 404
    
    return_url = request.json.get('return_url', f"{current_app.config['FRONTEND_URL']}/dashboard")
    
    session = StripeService.create_portal_session(
        user.subscription.stripe_customer_id,
        return_url
    )
    
    if not session:
        return jsonify({'error': 'Failed to create portal session'}), 500
    
    return jsonify({
        'portal_url': session.url
    }), 200


@bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhook events"""
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    webhook_secret = current_app.config['STRIPE_WEBHOOK_SECRET']
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError:
        return jsonify({'error': 'Invalid payload'}), 400
    except stripe.error.SignatureVerificationError:
        return jsonify({'error': 'Invalid signature'}), 400
    
    # Handle different event types
    event_type = event['type']
    data = event['data']['object']
    
    if event_type == 'checkout.session.completed':
        StripeService.handle_checkout_completed(data)
    
    elif event_type == 'customer.subscription.updated':
        StripeService.handle_subscription_updated(data)
    
    elif event_type == 'customer.subscription.deleted':
        StripeService.handle_subscription_deleted(data)
    
    return jsonify({'success': True}), 200


@bp.route('/subscription-status', methods=['GET'])
@token_required
def get_subscription_status(user):
    """Get current subscription status"""
    if not user.subscription:
        return jsonify({
            'has_subscription': False,
            'is_active': False
        }), 200
    
    return jsonify({
        'has_subscription': True,
        'subscription': user.subscription.to_dict()
    }), 200

