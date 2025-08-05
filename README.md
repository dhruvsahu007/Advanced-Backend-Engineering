# 🍽️ Advanced Backend Engineering - Progressive Food Delivery System

A comprehensive progressive food delivery application similar to Zomato, built across three versions using FastAPI, SQLAlchemy, and modern backend engineering practices.

## 📁 Project Structure

```
Advanced Backend Engineering/
├── zomato_v1/          # Basic Restaurant Management System
├── zomato_v2/          # Restaurant-Menu System with Relationships  
├── zomato_v3/          # Complete Food Delivery System
└── README.md           # This file
```

## 🎯 Project Overview

This project demonstrates progressive backend development by building a food delivery platform across three iterations, where each version builds upon the previous one with increasing complexity and features.

### 🏗️ Architecture & Tech Stack

- **Framework**: FastAPI (Python)
- **Database**: SQLite with Async SQLAlchemy
- **ORM**: SQLAlchemy 2.0 with async support
- **Validation**: Pydantic v2
- **API Documentation**: Automatic with FastAPI/Swagger
- **Database Driver**: aiosqlite for async operations

---

## 📋 Version Breakdown

### 🥇 Version 1: Basic Restaurant Management System
**Foundation Level - Single Table CRUD Operations**

**Features:**
- ✅ Complete CRUD operations for restaurants
- ✅ Restaurant data validation and error handling  
- ✅ Search restaurants by cuisine type
- ✅ Filter active/inactive restaurants
- ✅ Pagination support
- ✅ Phone number and rating validation
- ✅ Proper HTTP status codes

**Restaurant Model Includes:**
- id, name, description, cuisine_type
- address, phone_number, rating
- is_active, opening_time, closing_time
- created_at, updated_at timestamps

**API Endpoints:**
- `POST /restaurants/` - Create restaurant
- `GET /restaurants/` - List all restaurants (paginated)
- `GET /restaurants/{id}` - Get specific restaurant  
- `PUT /restaurants/{id}` - Update restaurant
- `DELETE /restaurants/{id}` - Delete restaurant
- `GET /restaurants/search?cuisine=` - Search by cuisine
- `GET /restaurants/active` - List active restaurants

---

### 🥈 Version 2: Restaurant-Menu System with Relationships
**Intermediate Level - One-to-Many Relationships**

**Features:**
- ✅ All Version 1 features
- ✅ Menu item management for restaurants
- ✅ One-to-Many relationship (Restaurant → Menu Items)
- ✅ Advanced querying with relationships
- ✅ Dietary preference filtering (vegetarian/vegan)
- ✅ Menu categorization and search
- ✅ Cascade delete operations
- ✅ Efficient relationship loading

**Menu Item Model Includes:**
- id, name, description, price, category
- is_vegetarian, is_vegan, is_available
- preparation_time, restaurant_id (FK)
- created_at, updated_at timestamps

**Additional API Endpoints:**
- `POST /restaurants/{id}/menu-items/` - Add menu item
- `GET /menu-items/` - List all menu items
- `GET /menu-items/{id}` - Get specific menu item
- `GET /menu-items/{id}/with-restaurant` - Get item with restaurant
- `GET /restaurants/{id}/menu` - Get restaurant's menu
- `GET /restaurants/{id}/with-menu` - Get restaurant with full menu
- `PUT /menu-items/{id}` - Update menu item
- `DELETE /menu-items/{id}` - Delete menu item
- `GET /menu-items/search` - Search with filters

---

### 🥇 Version 3: Complete Food Delivery System
**Advanced Level - Complex Multi-table Relationships**

**Features:**
- ✅ All Version 1 & 2 features
- ✅ Customer management system
- ✅ Complete order management with status tracking
- ✅ Order items with quantities and pricing
- ✅ Review and rating system
- ✅ Analytics and business insights
- ✅ Complex multi-table relationships
- ✅ Business logic validation

**New Models:**

**Customer Model:**
- id, name, email, phone_number, address
- is_active, created_at, updated_at

**Order Model:**
- id, customer_id (FK), restaurant_id (FK)
- order_status, total_amount, delivery_address
- special_instructions, order_date, delivery_time

**Order Item Model (Association with additional data):**
- id, order_id (FK), menu_item_id (FK)
- quantity, item_price, special_requests

**Review Model:**
- id, customer_id (FK), restaurant_id (FK), order_id (FK)
- rating (1-5), comment, created_at

**Complex Relationships:**
- Customer → Many Orders (One-to-Many)
- Restaurant → Many Orders (One-to-Many)  
- Order → Many Order Items → Many Menu Items (Many-to-Many with additional data)
- Customer → Many Reviews (One-to-Many)
- Restaurant → Many Reviews (One-to-Many)

**Order Status Workflow:**
`placed → confirmed → preparing → out_for_delivery → delivered → cancelled`

**Advanced API Endpoints:**

**Customer Management:**
- Full CRUD operations for customers

**Order Management:**
- `POST /customers/{id}/orders/` - Place new order
- `GET /orders/{id}` - Get order with full details
- `PUT /orders/{id}/status` - Update order status
- `GET /customers/{id}/orders` - Customer's order history
- `GET /restaurants/{id}/orders` - Restaurant's orders

**Review System:**
- `POST /orders/{id}/review` - Add review (only for completed orders)
- `GET /restaurants/{id}/reviews` - Get restaurant reviews
- `GET /customers/{id}/reviews` - Get customer's reviews

**Analytics:**
- `GET /restaurants/{id}/analytics` - Restaurant performance metrics
- `GET /customers/{id}/analytics` - Customer order analytics

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package installer)

### Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/dhruvsahu007/Advanced-Backend-Engineering.git
   cd Advanced-Backend-Engineering
   ```

2. **Choose a version to run:**
   ```bash
   cd zomato_v1  # or zomato_v2, zomato_v3
   ```

3. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application:**
   ```bash
   uvicorn main:app --reload
   ```

6. **Access the API:**
   - API Documentation: `http://localhost:8000/docs`
   - Alternative Docs: `http://localhost:8000/redoc`
   - API Base: `http://localhost:8000`

---

## 📚 API Documentation

Each version provides interactive API documentation via FastAPI's automatic Swagger UI:

- **Swagger UI**: `/docs` - Interactive API testing interface
- **ReDoc**: `/redoc` - Clean, readable documentation
- **OpenAPI Schema**: `/openapi.json` - Machine-readable API specification

### Example API Usage

**Create a Restaurant (All Versions):**
```bash
curl -X POST "http://localhost:8000/restaurants/" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Spicy Palace",
       "cuisine_type": "Indian",
       "address": "123 Food Street, City",
       "phone_number": "1234567890",
       "opening_time": "09:00:00",
       "closing_time": "23:00:00"
     }'
```

**Place an Order (Version 3):**
```bash
curl -X POST "http://localhost:8000/customers/1/orders/" \
     -H "Content-Type: application/json" \
     -d '{
       "restaurant_id": 1,
       "delivery_address": "456 Customer Lane, City",
       "order_items": [
         {
           "menu_item_id": 1,
           "quantity": 2,
           "special_requests": "Extra spicy"
         }
       ]
     }'
```

---

## 🏗️ Database Schema

### Version 1
- `restaurants` table with basic restaurant information

### Version 2  
- `restaurants` table
- `menu_items` table with foreign key to restaurants

### Version 3
- `restaurants` table
- `menu_items` table  
- `customers` table
- `orders` table with foreign keys to customers and restaurants
- `order_items` table (association table with additional data)
- `reviews` table with foreign keys to customers, restaurants, and orders

---

## 🔧 Technical Features

### Database Features
- **Async Operations**: Full async/await support with aiosqlite
- **Relationship Loading**: Efficient loading with `selectinload`
- **Cascade Operations**: Proper cascade delete for related data
- **Indexing**: Strategic database indexes for performance
- **Constraints**: Proper foreign key constraints and validations

### API Features
- **Pagination**: Consistent pagination across all list endpoints
- **Filtering**: Advanced filtering options for search and discovery
- **Validation**: Comprehensive input validation with Pydantic
- **Error Handling**: Proper HTTP status codes and error messages
- **Documentation**: Automatic API documentation generation

### Business Logic
- **Order Calculation**: Automatic total calculation based on menu prices
- **Status Workflow**: Enforced order status progression
- **Rating Updates**: Automatic restaurant rating calculation from reviews
- **Availability Checks**: Menu item availability validation during ordering

---

## 🧪 Testing

Each version can be tested using the interactive Swagger UI at `/docs`. The documentation provides:

- **Try It Out**: Interactive testing for all endpoints
- **Request/Response Examples**: Clear examples for all operations
- **Schema Documentation**: Detailed model schemas
- **Validation Errors**: Clear error messages for invalid inputs

---

## 📈 Analytics & Insights

Version 3 includes comprehensive analytics:

### Restaurant Analytics
- Total orders and revenue
- Average rating and review count
- Popular menu items
- Order status breakdown

### Customer Analytics  
- Total orders and spending
- Average order value
- Favorite restaurant and cuisine
- Order history patterns

---

## 🚦 Project Progression

This project demonstrates:

1. **Progressive Complexity**: Each version adds new layers of functionality
2. **Relationship Design**: From simple tables to complex multi-table relationships
3. **API Evolution**: From basic CRUD to complex business operations
4. **Data Modeling**: Proper database design and normalization
5. **Business Logic**: Real-world application requirements and constraints

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is for educational purposes and demonstrates modern backend engineering practices.

---

## 👨‍💻 Author

**Dhruv Sahu**
- GitHub: [@dhruvsahu007](https://github.com/dhruvsahu007)

---

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- SQLAlchemy for powerful ORM capabilities
- Pydantic for data validation
- The Python community for amazing tools and libraries

---

**Happy Coding! 🚀**
