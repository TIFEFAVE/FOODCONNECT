from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from models import MenuItem, Sale, SaleItem, Category
from app import db
from datetime import datetime, timedelta

bp = Blueprint('pos', __name__, url_prefix='/pos')

def admin_required(f):
    """Decorator to require admin access"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admin access required', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/')
@admin_required
def index():
    categories = Category.query.all()
    menu_items = MenuItem.query.filter_by(is_available=True).all()
    
    # Get today's sales summary
    today = datetime.utcnow().date()
    today_sales = Sale.query.filter(Sale.created_at >= today).all()
    today_total = sum(sale.total_amount for sale in today_sales)
    
    return render_template('admin/pos.html', 
                         categories=categories, 
                         menu_items=menu_items,
                         today_total=today_total,
                         today_sales_count=len(today_sales))

@bp.route('/process-sale', methods=['POST'])
@admin_required
def process_sale():
    customer_name = request.form.get('customer_name', '')
    payment_method = request.form['payment_method']
    notes = request.form.get('notes', '')
    
    # Get cart items from form
    cart_items = []
    total_amount = 0
    
    # Parse form data for cart items
    item_count = 0
    while f'item_{item_count}_id' in request.form:
        item_id = int(request.form[f'item_{item_count}_id'])
        quantity = int(request.form[f'item_{item_count}_quantity'])
        
        menu_item = MenuItem.query.get(item_id)
        if menu_item and quantity > 0:
            item_total = menu_item.price * quantity
            cart_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'price': menu_item.price
            })
            total_amount += item_total
        
        item_count += 1
    
    if not cart_items:
        flash('No items selected for sale', 'error')
        return redirect(url_for('pos.index'))
    
    # Create sale record
    sale = Sale(
        total_amount=total_amount,
        payment_method=payment_method,
        customer_name=customer_name,
        notes=notes
    )
    
    db.session.add(sale)
    db.session.flush()  # Get sale ID
    
    # Add sale items
    for item in cart_items:
        sale_item = SaleItem(
            sale_id=sale.id,
            menu_item_id=item['menu_item'].id,
            quantity=item['quantity'],
            price=item['price']
        )
        db.session.add(sale_item)
    
    db.session.commit()
    
    flash(f'Sale processed successfully! Total: ${total_amount:.2f}', 'success')
    return redirect(url_for('pos.index'))

@bp.route('/sales-history')
@admin_required
def sales_history():
    # Get date filter
    date_filter = request.args.get('date', datetime.utcnow().strftime('%Y-%m-%d'))
    
    try:
        filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
    except ValueError:
        filter_date = datetime.utcnow().date()
    
    # Get sales for the selected date
    sales = Sale.query.filter(
        Sale.created_at >= filter_date,
        Sale.created_at < filter_date + timedelta(days=1)
    ).order_by(Sale.created_at.desc()).all()
    
    # Calculate totals
    total_sales = len(sales)
    total_amount = sum(sale.total_amount for sale in sales)
    cash_total = sum(sale.total_amount for sale in sales if sale.payment_method == 'cash')
    card_total = sum(sale.total_amount for sale in sales if sale.payment_method == 'card')
    
    return render_template('admin/pos.html',
                         sales=sales,
                         filter_date=filter_date.strftime('%Y-%m-%d'),
                         total_sales=total_sales,
                         total_amount=total_amount,
                         cash_total=cash_total,
                         card_total=card_total,
                         show_history=True)
