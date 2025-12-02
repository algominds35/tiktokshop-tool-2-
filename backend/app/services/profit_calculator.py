from datetime import datetime
from app import db
from app.models.order import Order


class ProfitCalculator:
    """Service for calculating profit metrics from TikTok Shop data"""
    
    @staticmethod
    def process_order_data(order_data):
        """
        Process raw order data from TikTok API and extract financial info
        
        Args:
            order_data: Dictionary containing order information from TikTok API
            
        Returns:
            Dictionary with processed order financial data
        """
        # Extract basic order info
        order_id = order_data.get('id') or order_data.get('order_id', '')
        
        # Payment info
        payment_info = order_data.get('payment_info', {})
        
        # Financial amounts (TikTok returns in original currency)
        # We'll store in cents to avoid floating point issues
        total_amount = float(payment_info.get('total_amount', 0)) * 100
        
        # Extract fee breakdown
        # Note: Actual TikTok API structure may vary - adjust based on real API response
        platform_fee = float(payment_info.get('platform_fee', 0)) * 100
        payment_fee = float(payment_info.get('payment_fee', 0)) * 100
        shipping_fee = float(payment_info.get('shipping_fee', 0)) * 100
        
        # Seller discount/commission
        seller_discount = float(payment_info.get('seller_discount', 0)) * 100
        platform_discount = float(payment_info.get('platform_discount', 0)) * 100
        
        # Affiliate/creator commission
        affiliate_commission = float(payment_info.get('affiliate_commission', 0)) * 100
        
        # Refund amount
        refund_amount = float(payment_info.get('refund_amount', 0)) * 100
        
        # Other fees
        other_fees = float(payment_info.get('other_fees', 0)) * 100
        
        # Calculate net payout (what seller actually receives)
        net_payout = (
            total_amount 
            - platform_fee 
            - payment_fee 
            - shipping_fee 
            - affiliate_commission 
            - seller_discount
            - other_fees
            + platform_discount  # Platform discount is in seller's favor
        )
        
        # Extract product info
        line_items = order_data.get('line_items', [])
        product_name = ''
        product_id = ''
        sku_id = ''
        quantity = 1
        
        if line_items and len(line_items) > 0:
            first_item = line_items[0]
            product_name = first_item.get('product_name', '')
            product_id = first_item.get('product_id', '')
            sku_id = first_item.get('sku_id', '')
            quantity = first_item.get('quantity', 1)
        
        # Order status
        order_status = order_data.get('order_status', '')
        is_refunded = refund_amount > 0
        
        # Dates
        create_time = order_data.get('create_time', 0)
        order_date = datetime.fromtimestamp(create_time) if create_time else None
        
        return {
            'order_id': order_id,
            'product_name': product_name,
            'product_id': product_id,
            'sku_id': sku_id,
            'quantity': quantity,
            'gross_revenue_cents': int(total_amount),
            'platform_fee_cents': int(platform_fee),
            'payment_fee_cents': int(payment_fee),
            'shipping_fee_cents': int(shipping_fee),
            'creator_commission_cents': int(affiliate_commission),
            'refund_amount_cents': int(refund_amount),
            'other_fees_cents': int(other_fees),
            'net_payout_cents': int(net_payout),
            'order_status': order_status,
            'is_refunded': is_refunded,
            'order_date': order_date
        }
    
    @staticmethod
    def calculate_aggregate_metrics(shop_id, start_date=None, end_date=None):
        """
        Calculate aggregate profit metrics for a shop
        
        Returns:
            Dictionary with aggregate metrics
        """
        query = Order.query.filter_by(shop_id=shop_id)
        
        if start_date:
            query = query.filter(Order.order_date >= start_date)
        if end_date:
            query = query.filter(Order.order_date <= end_date)
        
        orders = query.all()
        
        if not orders:
            return {
                'gross_revenue': 0,
                'total_fees': 0,
                'platform_fees': 0,
                'payment_fees': 0,
                'shipping_fees': 0,
                'creator_commissions': 0,
                'refunds': 0,
                'other_fees': 0,
                'net_profit': 0,
                'profit_margin': 0,
                'order_count': 0
            }
        
        # Sum all amounts
        gross_revenue_cents = sum(o.gross_revenue_cents for o in orders)
        platform_fees_cents = sum(o.platform_fee_cents for o in orders)
        payment_fees_cents = sum(o.payment_fee_cents for o in orders)
        shipping_fees_cents = sum(o.shipping_fee_cents for o in orders)
        creator_commissions_cents = sum(o.creator_commission_cents for o in orders)
        refunds_cents = sum(o.refund_amount_cents for o in orders)
        other_fees_cents = sum(o.other_fees_cents for o in orders)
        
        total_fees_cents = (
            platform_fees_cents + 
            payment_fees_cents + 
            shipping_fees_cents + 
            creator_commissions_cents + 
            other_fees_cents
        )
        
        net_profit_cents = gross_revenue_cents - total_fees_cents - refunds_cents
        profit_margin = (net_profit_cents / gross_revenue_cents * 100) if gross_revenue_cents > 0 else 0
        
        return {
            'gross_revenue': round(gross_revenue_cents / 100, 2),
            'total_fees': round(total_fees_cents / 100, 2),
            'platform_fees': round(platform_fees_cents / 100, 2),
            'payment_fees': round(payment_fees_cents / 100, 2),
            'shipping_fees': round(shipping_fees_cents / 100, 2),
            'creator_commissions': round(creator_commissions_cents / 100, 2),
            'refunds': round(refunds_cents / 100, 2),
            'other_fees': round(other_fees_cents / 100, 2),
            'net_profit': round(net_profit_cents / 100, 2),
            'profit_margin': round(profit_margin, 2),
            'order_count': len(orders)
        }
    
    @staticmethod
    def calculate_product_profitability(shop_id):
        """
        Calculate profitability by product
        
        Returns:
            List of products with their profit metrics
        """
        orders = Order.query.filter_by(shop_id=shop_id).all()
        
        # Group by product_id
        products = {}
        
        for order in orders:
            product_id = order.product_id or 'unknown'
            
            if product_id not in products:
                products[product_id] = {
                    'product_id': product_id,
                    'product_name': order.product_name,
                    'order_count': 0,
                    'total_quantity': 0,
                    'gross_revenue_cents': 0,
                    'total_fees_cents': 0,
                    'net_profit_cents': 0
                }
            
            products[product_id]['order_count'] += 1
            products[product_id]['total_quantity'] += order.quantity
            products[product_id]['gross_revenue_cents'] += order.gross_revenue_cents
            
            fees = (
                order.platform_fee_cents +
                order.payment_fee_cents +
                order.shipping_fee_cents +
                order.creator_commission_cents +
                order.other_fees_cents +
                order.refund_amount_cents
            )
            products[product_id]['total_fees_cents'] += fees
            products[product_id]['net_profit_cents'] += order.calculate_profit_cents()
        
        # Convert to list and add calculated fields
        result = []
        for product_data in products.values():
            gross_revenue = product_data['gross_revenue_cents'] / 100
            total_fees = product_data['total_fees_cents'] / 100
            net_profit = product_data['net_profit_cents'] / 100
            profit_margin = (net_profit / gross_revenue * 100) if gross_revenue > 0 else 0
            
            result.append({
                'product_id': product_data['product_id'],
                'product_name': product_data['product_name'],
                'order_count': product_data['order_count'],
                'total_quantity': product_data['total_quantity'],
                'gross_revenue': round(gross_revenue, 2),
                'total_fees': round(total_fees, 2),
                'net_profit': round(net_profit, 2),
                'profit_margin': round(profit_margin, 2)
            })
        
        # Sort by net profit descending
        result.sort(key=lambda x: x['net_profit'], reverse=True)
        
        return result

