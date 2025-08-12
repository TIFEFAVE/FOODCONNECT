import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from models import User, Category, MenuItem, Order, OrderItem, Sale, SaleItem
from app import db, app

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin access"""
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admin access required', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def allowed_file(filename):
    """Check if file is allowed"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/dashboard')
@admin_required
def dashboard():
    # Get statistics
    total_users = User.query.filter_by(is_admin=False).count()
    total_categories = Category.query.count()
    total_menu_items = MenuItem.query.count()
    total_orders = Order.query.count()
    total_sales = Sale.query.count()
    
    # Recent orders
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_categories=total_categories,
                         total_menu_items=total_menu_items,
                         total_orders=total_orders,
                         total_sales=total_sales,
                         recent_orders=recent_orders)

@bp.route('/categories')
@admin_required
def categories():
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@bp.route('/categories/add', methods=['POST'])
@admin_required
def add_category():
    name = request.form['name']
    description = request.form.get('description', '')
    
    category = Category(name=name, description=description)
    db.session.add(category)
    db.session.commit()
    
    flash('Category added successfully', 'success')
    return redirect(url_for('admin.categories'))

@bp.route('/categories/edit/<int:id>', methods=['POST'])
@admin_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    category.name = request.form['name']
    category.description = request.form.get('description', '')
    
    db.session.commit()
    flash('Category updated successfully', 'success')
    return redirect(url_for('admin.categories'))

@bp.route('/categories/delete/<int:id>')
@admin_required
def delete_category(id):
    category = Category.query.get_or_404(id)
    
    # Check if category has menu items
    if category.menu_items:
        flash('Cannot delete category with menu items', 'error')
        return redirect(url_for('admin.categories'))
    
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully', 'success')
    return redirect(url_for('admin.categories'))

@bp.route('/menu')
@admin_required
def menu():
    menu_items = MenuItem.query.join(Category).all()
    categories = Category.query.all()
    return render_template('admin/menu.html', menu_items=menu_items, categories=categories)

@bp.route('/menu/add', methods=['POST'])
@admin_required
def add_menu_item():
    name = request.form['name']
    description = request.form.get('description', '')
    price = float(request.form['price'])
    category_id = int(request.form['category_id'])
    
    # Handle file upload
    image_filename = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Create unique filename
            import uuid
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Create upload directory if it doesn't exist
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            file.save(file_path)
            image_filename = unique_filename
    
    menu_item = MenuItem(
        name=name,
        description=description,
        price=price,
        category_id=category_id,
        image_filename=image_filename
    )
    
    db.session.add(menu_item)
    db.session.commit()
    
    flash('Menu item added successfully', 'success')
    return redirect(url_for('admin.menu'))

@bp.route('/menu/edit/<int:id>', methods=['POST'])
@admin_required
def edit_menu_item(id):
    menu_item = MenuItem.query.get_or_404(id)
    menu_item.name = request.form['name']
    menu_item.description = request.form.get('description', '')
    menu_item.price = float(request.form['price'])
    menu_item.category_id = int(request.form['category_id'])
    menu_item.is_available = 'is_available' in request.form
    
    # Handle file upload
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Create unique filename
            import uuid
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Create upload directory if it doesn't exist
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            file.save(file_path)
            
            # Remove old image file if exists
            if menu_item.image_filename:
                old_file_path = os.path.join(app.config['UPLOAD_FOLDER'], menu_item.image_filename)
                if os.path.exists(old_file_path):
                    os.remove(old_file_path)
            
            menu_item.image_filename = unique_filename
    
    db.session.commit()
    flash('Menu item updated successfully', 'success')
    return redirect(url_for('admin.menu'))

@bp.route('/menu/delete/<int:id>')
@admin_required
def delete_menu_item(id):
    menu_item = MenuItem.query.get_or_404(id)
    
    # Remove image file if exists
    if menu_item.image_filename:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], menu_item.image_filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    db.session.delete(menu_item)
    db.session.commit()
    flash('Menu item deleted successfully', 'success')
    return redirect(url_for('admin.menu'))

@bp.route('/users')
@admin_required
def users():
    users = User.query.filter_by(is_admin=False).all()
    return render_template('admin/users.html', users=users)

@bp.route('/users/delete/<int:id>')
@admin_required
def delete_user(id):
    user = User.query.get_or_404(id)
    
    if user.is_admin:
        flash('Cannot delete admin user', 'error')
        return redirect(url_for('admin.users'))
    
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully', 'success')
    return redirect(url_for('admin.users'))

@bp.route('/orders')
@admin_required
def orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@bp.route('/orders/update-status/<int:id>')
@admin_required
def update_order_status(id):
    order = Order.query.get_or_404(id)
    new_status = request.args.get('status')
    
    if new_status in ['pending', 'preparing', 'ready', 'delivered', 'cancelled']:
        order.status = new_status
        db.session.commit()
        flash(f'Order status updated to {new_status}', 'success')
    else:
        flash('Invalid status', 'error')
    
    return redirect(url_for('admin.orders'))
