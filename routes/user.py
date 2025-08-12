from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import User, Category, MenuItem, Order, OrderItem
from app import db
from datetime import datetime

bp = Blueprint('user', __name__, url_prefix='/user')

def login_required(f):
    """Decorator to require user login"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@bp.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    # Get recent orders
    recent_orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).limit(5).all()
    
    # Get featured menu items (latest 6 items)
    featured_items = MenuItem.query.filter_by(is_available=True).order_by(MenuItem.created_at.desc()).limit(6).all()
    
    return render_template('user/dashboard.html', user=user, recent_orders=recent_orders, featured_items=featured_items)

@bp.route('/menu')
@login_required
def menu():
    category_id = request.args.get('category')
    search = request.args.get('search', '')
    
    categories = Category.query.all()
    
    # Build query
    query = MenuItem.query.filter_by(is_available=True)
    
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    if search:
        query = query.filter(MenuItem.name.contains(search) | MenuItem.description.contains(search))
    
    menu_items = query.all()
    
    return render_template('user/menu.html', menu_items=menu_items, categories=categories, 
                         selected_category=int(category_id) if category_id else None, search=search)

@bp.route('/add-to-cart/<int:item_id>')
@login_required
def add_to_cart(item_id):
    quantity = int(request.args.get('quantity', 1))
    
    # Initialize cart in session if not exists
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    item_id_str = str(item_id)
    
    if item_id_str in cart:
        cart[item_id_str] += quantity
    else:
        cart[item_id_str] = quantity
    
    session['cart'] = cart
    session.modified = True
    
    flash('Item added to cart', 'success')
    return redirect(url_for('user.menu'))

@bp.route('/cart')
@login_required
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    
    for item_id, quantity in cart.items():
        menu_item = MenuItem.query.get(int(item_id))
        if menu_item:
            item_total = menu_item.price * quantity
            cart_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'total': item_total
            })
            total += item_total
    
    return render_template('user/cart.html', cart_items=cart_items, total=total)

@bp.route('/update-cart/<int:item_id>')
@login_required
def update_cart(item_id):
    quantity = int(request.args.get('quantity', 1))
    
    if 'cart' in session:
        cart = session['cart']
        item_id_str = str(item_id)
        
        if quantity > 0:
            cart[item_id_str] = quantity
        else:
            cart.pop(item_id_str, None)
        
        session['cart'] = cart
        session.modified = True
    
    return redirect(url_for('user.cart'))

@bp.route('/remove-from-cart/<int:item_id>')
@login_required
def remove_from_cart(item_id):
    if 'cart' in session:
        cart = session['cart']
        cart.pop(str(item_id), None)
        session['cart'] = cart
        session.modified = True
    
    flash('Item removed from cart', 'success')
    return redirect(url_for('user.cart'))

@bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('user.menu'))
    
    if request.method == 'POST':
        user_id = session['user_id']
        delivery_address = request.form['delivery_address']
        phone = request.form['phone']
        notes = request.form.get('notes', '')
        
        # Calculate total
        total = 0
        order_items = []
        
        for item_id, quantity in cart.items():
            menu_item = MenuItem.query.get(int(item_id))
            if menu_item:
                item_total = menu_item.price * quantity
                total += item_total
                order_items.append({
                    'menu_item': menu_item,
                    'quantity': quantity,
                    'price': menu_item.price
                })
        
        # Create order
        order = Order(
            user_id=user_id,
            total_amount=total,
            delivery_address=delivery_address,
            phone=phone,
            notes=notes
        )
        
        db.session.add(order)
        db.session.flush()  # Get order ID
        
        # Add order items
        for item in order_items:
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=item['menu_item'].id,
                quantity=item['quantity'],
                price=item['price']
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        # Clear cart
        session['cart'] = {}
        session.modified = True
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('user.orders'))
    
    # GET request - show checkout form
    cart_items = []
    total = 0
    
    for item_id, quantity in cart.items():
        menu_item = MenuItem.query.get(int(item_id))
        if menu_item:
            item_total = menu_item.price * quantity
            cart_items.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'total': item_total
            })
            total += item_total
    
    user = User.query.get(session['user_id'])
    return render_template('user/checkout.html', cart_items=cart_items, total=total, user=user)

@bp.route('/orders')
@login_required
def orders():
    user_id = session['user_id']
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    return render_template('user/orders.html', orders=orders)

@bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    if request.method == 'POST':
        user.full_name = request.form['full_name']
        user.email = request.form['email']
        user.phone = request.form.get('phone', '')
        user.address = request.form.get('address', '')
        
        db.session.commit()
        flash('Profile updated successfully', 'success')
        return redirect(url_for('user.profile'))
    
    return render_template('user/profile.html', user=user)
