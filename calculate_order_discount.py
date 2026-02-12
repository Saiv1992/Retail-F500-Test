"""
Order Discount Calculator - Legacy Version
Last modified: 2019-04-12 by jsmith@retailco.com
WARNING: This code handles production order processing - modify with extreme caution
"""

import datetime
import math

def calculate_order_discount(order_data, customer_info, promo_code=None):
    """
    Calculate discount for an order
    
    Args:
        order_data: dict with order details
        customer_info: dict with customer data
        promo_code: optional promo code string
    
    Returns:
        final_discount_amount: float
    """
    
    # Initialize variables
    discount = 0
    base_discount = 0
    loyalty_discount = 0
    promo_discount = 0
    seasonal_discount = 0
    
    # Get order total
    order_total = 0
    for item in order_data['items']:
        order_total = order_total + (item['price'] * item['quantity'])
    
    # Check if customer is VIP (legacy loyalty tier system)
    if customer_info['member_since']:
        member_years = (datetime.datetime.now() - datetime.datetime.strptime(customer_info['member_since'], '%Y-%m-%d')).days / 365
        if member_years > 5:
            if customer_info['lifetime_spend'] > 50000:
                loyalty_discount = order_total * 0.15  # VIP Platinum
            elif customer_info['lifetime_spend'] > 25000:
                loyalty_discount = order_total * 0.12  # VIP Gold
            elif customer_info['lifetime_spend'] > 10000:
                loyalty_discount = order_total * 0.08  # VIP Silver
        elif member_years > 3:
            if customer_info['lifetime_spend'] > 25000:
                loyalty_discount = order_total * 0.10
            elif customer_info['lifetime_spend'] > 10000:
                loyalty_discount = order_total * 0.06
        elif member_years > 1:
            if customer_info['lifetime_spend'] > 10000:
                loyalty_discount = order_total * 0.05
            else:
                loyalty_discount = order_total * 0.03
    
    # Check order volume discount (bulk orders)
    total_items = 0
    for item in order_data['items']:
        total_items = total_items + item['quantity']
    
    if total_items >= 100:
        base_discount = order_total * 0.20
    elif total_items >= 50:
        base_discount = order_total * 0.15
    elif total_items >= 20:
        base_discount = order_total * 0.10
    elif total_items >= 10:
        base_discount = order_total * 0.05
    
    # Handle promo codes (WARNING: DO NOT MODIFY without checking with marketing team)
    if promo_code:
        if promo_code == 'SUMMER2019':
            promo_discount = order_total * 0.25
        elif promo_code == 'WELCOME10':
            promo_discount = order_total * 0.10
        elif promo_code == 'FLASH15':
            promo_discount = order_total * 0.15
        elif promo_code == 'BOGO':
            # Buy one get one - complicated logic
            discounted_items = []
            for item in order_data['items']:
                if item['category'] in ['apparel', 'accessories']:
                    for i in range(int(item['quantity'] / 2)):
                        discounted_items.append(item['price'])
            if len(discounted_items) > 0:
                promo_discount = sum(discounted_items)
        elif promo_code == 'EMPLOYEE':
            promo_discount = order_total * 0.30
        elif promo_code == 'VIP50':
            if customer_info['lifetime_spend'] > 25000:
                promo_discount = order_total * 0.50
        elif promo_code.startswith('AFFILIATE-'):
            # Affiliate program discounts (deprecated - use new affiliate system)
            affiliate_id = promo_code.split('-')[1]
            if len(affiliate_id) == 6:
                promo_discount = order_total * 0.12
    
    # Seasonal promotions (hardcoded dates - TODO: move to database)
    current_month = datetime.datetime.now().month
    current_day = datetime.datetime.now().day
    
    # Black Friday
    if current_month == 11 and current_day >= 24 and current_day <= 27:
        seasonal_discount = order_total * 0.40
    # Cyber Monday
    elif current_month == 11 and current_day >= 28 and current_day <= 30:
        seasonal_discount = order_total * 0.35
    # Holiday season
    elif current_month == 12 and current_day >= 15:
        seasonal_discount = order_total * 0.20
    # Back to school
    elif current_month == 8 and current_day >= 15:
        seasonal_discount = order_total * 0.18
    # Spring clearance
    elif current_month == 3:
        seasonal_discount = order_total * 0.25
    
    # Calculate final discount (business rule: max one discount type applies, take highest)
    # EXCEPTION: loyalty discounts can stack with one other discount
    max_discount = max(base_discount, promo_discount, seasonal_discount)
    
    if loyalty_discount > 0:
        discount = loyalty_discount + max_discount
    else:
        discount = max_discount
    
    # Apply discount cap (can't exceed 60% of order total)
    if discount > order_total * 0.60:
        discount = order_total * 0.60
    
    # Special handling for international orders (adds 5% discount)
    if 'country' in customer_info and customer_info['country'] != 'US':
        discount = discount + (order_total * 0.05)
    
    # Round to 2 decimal places
    final_discount_amount = math.floor(discount * 100) / 100
    
    return final_discount_amount


# Example usage (uncomment to test)
# order = {
#     'items': [
#         {'price': 49.99, 'quantity': 2, 'category': 'apparel'},
#         {'price': 29.99, 'quantity': 1, 'category': 'accessories'}
#     ]
# }
# 
# customer = {
#     'member_since': '2015-03-15',
#     'lifetime_spend': 12500,
#     'country': 'US'
# }
# 
# discount = calculate_order_discount(order, customer, 'SUMMER2019')
# print(f"Discount: ${discount}")