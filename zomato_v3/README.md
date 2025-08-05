# Zomato V3 - Complete Food Delivery System

A complete food delivery ecosystem with customers, orders, delivery tracking, and reviews with complex multi-table relationships.

## Features

- All features from Version 1 & 2
- Customer management system
- Complete order management with status tracking
- Order items with quantity and pricing
- Review and rating system
- Analytics endpoints for restaurants and customers
- Complex multi-table relationships
- Business logic validation

## Models

### Customer
- Complete customer profile management
- Order history tracking
- Review management

### Order System
- Order placement and tracking
- Order status workflow: placed → confirmed → preparing → out_for_delivery → delivered → cancelled
- Order items with quantities and pricing
- Total calculation and validation

### Review System
- Customer reviews for completed orders
- Restaurant rating calculations
- Review sentiment tracking

## Installation

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
uvicorn main:app --reload
```

## API Endpoints

### Customer Management
- Full CRUD operations for customers

### Order Management
- `POST /customers/{customer_id}/orders/` - Place new order
- `GET /orders/{order_id}` - Get order with full details
- `PUT /orders/{order_id}/status` - Update order status
- `GET /customers/{customer_id}/orders` - Customer's order history
- `GET /restaurants/{restaurant_id}/orders` - Restaurant's orders

### Review System
- `POST /orders/{order_id}/review` - Add review after order completion
- `GET /restaurants/{restaurant_id}/reviews` - Get restaurant reviews
- `GET /customers/{customer_id}/reviews` - Get customer's reviews

### Analytics
- `GET /restaurants/{restaurant_id}/analytics` - Restaurant performance metrics
- `GET /customers/{customer_id}/analytics` - Customer order analytics

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.
