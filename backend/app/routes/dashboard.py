from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from app.models.shop import Shop
from app.services.profit_calculator import ProfitCalculator
from app.utils.jwt_utils import token_required, subscription_required

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@bp.route('/metrics/<int:shop_id>', methods=['GET'])
@token_required
@subscription_required
def get_metrics(user, shop_id):
    """Get aggregate profit metrics for a shop"""
    shop = Shop.query.filter_by(id=shop_id, user_id=user.id).first()
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Get date range from query params (default: last 30 days)
    days = request.args.get('days', 30, type=int)
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Calculate metrics
    metrics = ProfitCalculator.calculate_aggregate_metrics(
        shop_id=shop.id,
        start_date=start_date,
        end_date=end_date
    )
    
    return jsonify({
        'metrics': metrics,
        'date_range': {
            'start': start_date.isoformat(),
            'end': end_date.isoformat(),
            'days': days
        }
    }), 200


@bp.route('/products/<int:shop_id>', methods=['GET'])
@token_required
@subscription_required
def get_product_profitability(user, shop_id):
    """Get profitability breakdown by product"""
    shop = Shop.query.filter_by(id=shop_id, user_id=user.id).first()
    
    if not shop:
        return jsonify({'error': 'Shop not found'}), 404
    
    # Calculate product profitability
    products = ProfitCalculator.calculate_product_profitability(shop.id)
    
    return jsonify({
        'products': products
    }), 200


@bp.route('/overview', methods=['GET'])
@token_required
def get_overview(user):
    """
    Get overview of all connected shops
    (No subscription required for basic overview)
    """
    shops = Shop.query.filter_by(user_id=user.id, is_connected=True).all()
    
    overview = []
    for shop in shops:
        # Get basic metrics for last 30 days
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        metrics = ProfitCalculator.calculate_aggregate_metrics(
            shop_id=shop.id,
            start_date=start_date,
            end_date=end_date
        )
        
        overview.append({
            'shop': shop.to_dict(),
            'metrics': metrics
        })
    
    return jsonify({
        'shops': overview
    }), 200

