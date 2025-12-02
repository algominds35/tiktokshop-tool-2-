from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from app import db
from app.models.shop import Shop
from app.models.order import Order
from app.services.tiktok_auth import TikTokAuthService
from app.services.tiktok_api import TikTokAPIService
from app.services.profit_calculator import ProfitCalculator
from app.utils.jwt_utils import token_required

bp = Blueprint('tiktok', __name__, url_prefix='/api/tiktok')


@bp.route('/auth-url', methods=['GET'])
def get_auth_url():
    """Generate TikTok OAuth authorization URL"""
    state = request.args.get('state', 'random_state')
    auth_url = TikTokAuthService.generate_authorization_url(state)
    
    return jsonify({
        'auth_url': auth_url
    }), 200


@bp.route('/callback', methods=['POST'])
def oauth_callback():
    """
    Handle TikTok OAuth callback
    Exchange auth code for access token and save shop connection
    """
    data = request.json
    auth_code = data.get('code')
    user_id = data.get('user_id')
    
    if not auth_code:
        return jsonify({'error': 'Authorization code required'}), 400
    
    # Exchange code for token
    result = TikTokAuthService.exchange_code_for_token(auth_code)
    
    if not result['success']:
        return jsonify({'error': result['error']}), 400
    
    token_data = result['data']
    access_token = token_data.get('access_token')
    refresh_token = token_data.get('refresh_token')
    expires_in = token_data.get('access_token_expire_in', 0)
    
    # Shop information
    shop_id = token_data.get('shop_id') or token_data.get('seller_id', '')
    shop_name = token_data.get('shop_name', '')
    shop_cipher = token_data.get('shop_cipher', '')
    
    # Calculate token expiration
    token_expires_at = None
    if expires_in:
        from datetime import datetime, timedelta
        token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
    
    # Save or update shop
    shop = Shop.query.filter_by(shop_id=shop_id).first()
    
    if shop:
        # Update existing shop
        shop.access_token = access_token
        shop.refresh_token = refresh_token
        shop.token_expires_at = token_expires_at
        shop.shop_name = shop_name
        shop.shop_cipher = shop_cipher
        shop.is_connected = True
    else:
        # Create new shop
        shop = Shop(
            user_id=user_id,
            shop_id=shop_id,
            shop_name=shop_name,
            shop_cipher=shop_cipher,
            access_token=access_token,
            refresh_token=refresh_token,
            token_expires_at=token_expires_at,
            is_connected=True
        )
        db.session.add(shop)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'shop': shop.to_dict(),
        'tiktok_user_id': token_data.get('open_id', '')  # TikTok user ID
    }), 200


@bp.route('/shops', methods=['GET'])
@token_required
def get_shops(user):
    """Get all connected TikTok shops for current user"""
    shops = Shop.query.filter_by(user_id=user.id, is_connected=True).all()
    
    return jsonify({
        'shops': [shop.to_dict() for shop in shops]
    }), 200


@bp.route('/sync/<int:shop_id>', methods=['POST'])
@token_required
def sync_shop_data(user, shop_id):
    """Sync order data from TikTok Shop API"""
    shop = Shop.query.filter_by(id=shop_id, user_id=user.id).first()
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Initialize TikTok API service
    api_service = TikTokAPIService(shop)
    
    # Fetch orders (last 90 days)
    try:
        orders = api_service.get_orders()
        
        if not orders:
            return jsonify({
                'success': True,
                'message': 'No orders found',
                'synced_count': 0
            }), 200
        
        synced_count = 0
        
        # Process and save orders
        for order_data in orders:
            try:
                processed_order = ProfitCalculator.process_order_data(order_data)
                
                # Check if order already exists
                existing_order = Order.query.filter_by(
                    order_id=processed_order['order_id']
                ).first()
                
                if existing_order:
                    # Update existing order
                    for key, value in processed_order.items():
                        if hasattr(existing_order, key):
                            setattr(existing_order, key, value)
                else:
                    # Create new order
                    new_order = Order(
                        shop_id=shop.id,
                        **processed_order
                    )
                    db.session.add(new_order)
                
                synced_count += 1
                
            except Exception as e:
                current_app.logger.error(f"Failed to process order: {str(e)}")
                continue
        
        # Update last synced timestamp
        shop.last_synced_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Synced {synced_count} orders',
            'synced_count': synced_count
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Sync failed: {str(e)}")
        return jsonify({'error': f'Sync failed: {str(e)}'}), 500


@bp.route('/disconnect/<int:shop_id>', methods=['POST'])
@token_required
def disconnect_shop(user, shop_id):
    """Disconnect a TikTok shop"""
    shop = Shop.query.filter_by(id=shop_id, user_id=user.id).first()
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    shop.is_connected = False
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Shop disconnected'
    }), 200

