"""
Seed script to populate the database with demo data
Run this script to add sample data to the Food Connect application
"""
import os
import sys
sys.path.append('.')

from app import app, db
from models import User, Category, MenuItem, Order, OrderItem, Sale, SaleItem
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

def create_demo_data():
    with app.app_context():
        # Clear existing data (except admin)
        admin_user = User.query.filter_by(username='admin').first()
        
        # Delete existing records
        SaleItem.query.delete()
        Sale.query.delete()
        OrderItem.query.delete()
        Order.query.delete()
        MenuItem.query.delete()
        Category.query.delete()
        User.query.filter(User.username != 'admin').delete()
        
        db.session.commit()
        print("Cleared existing demo data (kept admin user)")
        
        # Create Categories
        categories_data = [
            {"name": "Appetizers", "description": "Start your meal with our delicious appetizers"},
            {"name": "Main Courses", "description": "Hearty and satisfying main dishes"},
            {"name": "Desserts", "description": "Sweet treats to end your meal perfectly"},
            {"name": "Beverages", "description": "Refreshing drinks and beverages"},
            {"name": "Soups", "description": "Warm and comforting soups"},
            {"name": "Salads", "description": "Fresh and healthy salad options"},
            {"name": "Pizza", "description": "Wood-fired pizzas with fresh toppings"},
            {"name": "Pasta", "description": "Traditional Italian pasta dishes"},
        ]
        
        categories = []
        for cat_data in categories_data:
            category = Category(**cat_data)
            categories.append(category)
            db.session.add(category)
        
        db.session.commit()
        print(f"Created {len(categories)} categories")
        
        # Create Menu Items (at least 10 items with variety)
        menu_items_data = [
            # Appetizers
            {"name": "Buffalo Wings", "description": "Crispy chicken wings with spicy buffalo sauce", "price": 2500, "category": "Appetizers", "image": "Buffalo_wings_appetizer_251957bd.png"},
            {"name": "Mozzarella Sticks", "description": "Golden fried mozzarella with marinara sauce", "price": 2000, "category": "Appetizers", "image": "Mozzarella_sticks_appetizer_03eb4159.png"},
            {"name": "Loaded Nachos", "description": "Tortilla chips with cheese, jalapeños, and sour cream", "price": 3000, "category": "Appetizers"},
            
            # Main Courses
            {"name": "Grilled Salmon", "description": "Fresh Atlantic salmon with lemon herb butter", "price": 5000, "category": "Main Courses", "image": "Grilled_salmon_main_course_dc42e57e.png"},
            {"name": "BBQ Ribs", "description": "Tender pork ribs with homemade BBQ sauce", "price": 4500, "category": "Main Courses"},
            {"name": "Chicken Parmesan", "description": "Breaded chicken breast with marinara and mozzarella", "price": 4000, "category": "Main Courses"},
            {"name": "Ribeye Steak", "description": "12oz prime ribeye steak grilled to perfection", "price": 6500, "category": "Main Courses"},
            
            # Pizza
            {"name": "Margherita Pizza", "description": "Fresh tomatoes, mozzarella, and basil", "price": 3500, "category": "Pizza", "image": "Margherita_pizza_f6daf53b.png"},
            {"name": "Pepperoni Pizza", "description": "Classic pepperoni with mozzarella cheese", "price": 3800, "category": "Pizza"},
            {"name": "Supreme Pizza", "description": "Pepperoni, sausage, peppers, onions, and mushrooms", "price": 4500, "category": "Pizza"},
            
            # Pasta
            {"name": "Fettuccine Alfredo", "description": "Creamy alfredo sauce with fresh fettuccine", "price": 3600, "category": "Pasta"},
            {"name": "Spaghetti Carbonara", "description": "Traditional carbonara with eggs, cheese, and pancetta", "price": 4000, "category": "Pasta"},
            
            # Salads
            {"name": "Caesar Salad", "description": "Romaine lettuce with parmesan and croutons", "price": 2400, "category": "Salads"},
            {"name": "Greek Salad", "description": "Mixed greens with feta, olives, and Greek dressing", "price": 2800, "category": "Salads"},
            
            # Soups
            {"name": "Tomato Basil Soup", "description": "Creamy tomato soup with fresh basil", "price": 1600, "category": "Soups"},
            {"name": "Chicken Noodle Soup", "description": "Classic comfort soup with tender chicken", "price": 1800, "category": "Soups"},
            
            # Desserts
            {"name": "Chocolate Cake", "description": "Rich chocolate cake with chocolate frosting", "price": 1800, "category": "Desserts", "image": "Chocolate_cake_dessert_6d9b09e7.png"},
            {"name": "Cheesecake", "description": "New York style cheesecake with berry sauce", "price": 2000, "category": "Desserts"},
            {"name": "Tiramisu", "description": "Classic Italian dessert with coffee and mascarpone", "price": 2200, "category": "Desserts"},
            
            # Beverages
            {"name": "Fresh Orange Juice", "description": "Freshly squeezed orange juice", "price": 1000, "category": "Beverages"},
            {"name": "Iced Tea", "description": "Refreshing iced tea with lemon", "price": 800, "category": "Beverages"},
            {"name": "Coffee", "description": "Freshly brewed premium coffee", "price": 600, "category": "Beverages"},
            {"name": "Craft Beer", "description": "Local craft beer selection", "price": 1200, "category": "Beverages"},
        ]
        
        menu_items = []
        for item_data in menu_items_data:
            category = next(cat for cat in categories if cat.name == item_data["category"])
            menu_item = MenuItem(
                name=item_data["name"],
                description=item_data["description"],
                price=item_data["price"],
                category_id=category.id,
                is_available=True,
                image_filename=item_data.get("image")
            )
            menu_items.append(menu_item)
            db.session.add(menu_item)
        
        db.session.commit()
        print(f"Created {len(menu_items)} menu items")
        
        # Create Demo Users
        demo_users_data = [
            {"username": "john_doe", "email": "john@example.com", "full_name": "John Doe", "phone": "555-0101", "address": "123 Main St, Anytown, USA"},
            {"username": "jane_smith", "email": "jane@example.com", "full_name": "Jane Smith", "phone": "555-0102", "address": "456 Oak Ave, Somewhere, USA"},
            {"username": "mike_johnson", "email": "mike@example.com", "full_name": "Mike Johnson", "phone": "555-0103", "address": "789 Pine Rd, Elsewhere, USA"},
            {"username": "sarah_wilson", "email": "sarah@example.com", "full_name": "Sarah Wilson", "phone": "555-0104", "address": "321 Elm St, Nowhere, USA"},
            {"username": "david_brown", "email": "david@example.com", "full_name": "David Brown", "phone": "555-0105", "address": "654 Maple Dr, Anywhere, USA"},
        ]
        
        demo_users = []
        for user_data in demo_users_data:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                password_hash=generate_password_hash("password123"),
                full_name=user_data["full_name"],
                phone=user_data["phone"],
                address=user_data["address"],
                is_admin=False
            )
            demo_users.append(user)
            db.session.add(user)
        
        db.session.commit()
        print(f"Created {len(demo_users)} demo users")
        
        # Create Demo Orders with various statuses
        order_statuses = ['pending', 'preparing', 'ready', 'delivered', 'cancelled']
        
        for i in range(15):  # Create 15 demo orders
            user = random.choice(demo_users)
            status = random.choice(order_statuses)
            
            # Create order date within last 30 days
            order_date = datetime.now() - timedelta(days=random.randint(0, 30))
            
            # Select random menu items for the order
            num_items = random.randint(1, 5)
            order_items_data = random.sample(menu_items, num_items)
            
            total_amount = 0
            order = Order(
                user_id=user.id,
                status=status,
                delivery_address=user.address,
                phone=user.phone,
                notes=f"Demo order #{i+1}",
                created_at=order_date,
                updated_at=order_date,
                total_amount=0  # Will calculate below
            )
            db.session.add(order)
            db.session.flush()  # Get order ID
            
            # Add order items
            for menu_item in order_items_data:
                quantity = random.randint(1, 3)
                item_total = menu_item.price * quantity
                total_amount += item_total
                
                order_item = OrderItem(
                    order_id=order.id,
                    menu_item_id=menu_item.id,
                    quantity=quantity,
                    price=menu_item.price
                )
                db.session.add(order_item)
            
            order.total_amount = total_amount
        
        db.session.commit()
        print("Created 15 demo orders")
        
        # Create Demo POS Sales
        payment_methods = ['cash', 'card']
        
        for i in range(12):  # Create 12 POS sales
            # Create sales within last 7 days
            sale_date = datetime.now() - timedelta(days=random.randint(0, 7))
            
            # Select random menu items for the sale
            num_items = random.randint(1, 4)
            sale_items_data = random.sample(menu_items, num_items)
            
            total_amount = 0
            sale = Sale(
                payment_method=random.choice(payment_methods),
                customer_name=f"Customer #{i+1}" if random.choice([True, False]) else None,
                notes=f"POS Sale #{i+1}",
                created_at=sale_date,
                total_amount=0  # Will calculate below
            )
            db.session.add(sale)
            db.session.flush()  # Get sale ID
            
            # Add sale items
            for menu_item in sale_items_data:
                quantity = random.randint(1, 2)
                item_total = menu_item.price * quantity
                total_amount += item_total
                
                sale_item = SaleItem(
                    sale_id=sale.id,
                    menu_item_id=menu_item.id,
                    quantity=quantity,
                    price=menu_item.price
                )
                db.session.add(sale_item)
            
            sale.total_amount = total_amount
        
        db.session.commit()
        print("Created 12 POS sales")
        
        print("\n=== Demo Data Summary ===")
        print(f"Categories: {Category.query.count()}")
        print(f"Menu Items: {MenuItem.query.count()}")
        print(f"Users: {User.query.filter_by(is_admin=False).count()} (+ 1 admin)")
        print(f"Orders: {Order.query.count()}")
        print(f"POS Sales: {Sale.query.count()}")
        print("\n=== Login Credentials ===")
        print("Admin: admin / admin123")
        print("Demo Users: any username above / password123")
        print("\nDemo data creation completed successfully!")

if __name__ == "__main__":
    create_demo_data()