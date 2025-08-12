# Overview

Food Connect is a comprehensive food ordering and restaurant management system built with Flask. The application serves both customers and restaurant administrators, providing a complete solution for menu management, order processing, and point-of-sale operations. Customers can browse menus, place orders, and track their order status, while administrators can manage menu items, categories, users, and process orders through an integrated POS system.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
The application is built using Flask with a modular blueprint structure for organizing different functional areas. The core components include:

- **Flask Application**: Main application with session-based authentication and database configuration
- **Blueprint Organization**: Separate blueprints for authentication, admin, user, and POS functionality
- **SQLAlchemy ORM**: Database abstraction layer with declarative models for data management
- **Session Management**: Flask sessions for user authentication and shopping cart state

## Database Design
The system uses SQLite for development with support for PostgreSQL in production through environment configuration. Key entities include:

- **User Model**: Handles both customers and administrators with role-based access
- **Category/MenuItem Models**: Hierarchical menu structure with image support
- **Order/OrderItem Models**: Order management with status tracking
- **Sale/SaleItem Models**: Point-of-sale transaction records

## Frontend Architecture
The frontend uses a traditional server-side rendered approach with:

- **Jinja2 Templates**: Template inheritance with base layout and specialized views
- **Bootstrap CSS Framework**: Responsive design with custom orange/yellow color scheme
- **Vanilla JavaScript**: Basic interactivity for forms, alerts, and POS functionality

## Authentication & Authorization
The application implements role-based access control:

- **Session-based Authentication**: User sessions stored server-side
- **Role Separation**: Admin and regular user roles with different access levels
- **Decorator-based Protection**: Function decorators for protecting admin and user routes

## File Upload System
Image management for menu items using local file storage:

- **Secure Filename Handling**: Prevention of path traversal attacks
- **File Type Validation**: Restricted to image file types
- **Size Limitations**: 16MB maximum file size with configurable upload folder

## Business Logic Separation
The application separates concerns across different modules:

- **Models**: Pure data models without business logic
- **Routes**: Request handling and response generation
- **Templates**: Presentation layer with reusable components

# External Dependencies

## Core Framework Dependencies
- **Flask**: Main web framework for application structure
- **SQLAlchemy**: Database ORM for data persistence and relationships
- **Werkzeug**: WSGI utilities including password hashing and secure filename handling

## Frontend Dependencies
- **Bootstrap 5.1.3**: CSS framework for responsive design and UI components
- **Font Awesome 6.0.0**: Icon library for user interface elements
- **CDN-based Delivery**: External CDN hosting for frontend assets

## Development Tools
- **SQLite**: Default development database (file-based)
- **Flask Debug Mode**: Development server with hot reloading
- **Environment Variables**: Configuration management for different deployment environments

## Deployment Considerations
- **ProxyFix Middleware**: Header handling for reverse proxy deployments
- **Database URL Configuration**: Environment-based database connection strings
- **Session Secret Management**: Configurable session encryption keys
- **File Upload Directory**: Configurable upload paths for different environments