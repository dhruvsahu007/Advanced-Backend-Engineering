# Zomato V1 - Basic Restaurant Management System

A basic restaurant listing system that provides CRUD operations for restaurant management.

## Features

- Complete CRUD operations for restaurants
- Restaurant data validation and error handling
- Search restaurants by cuisine type
- Filter active restaurants
- Pagination support
- Proper API documentation with FastAPI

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

- `POST /restaurants/` - Create new restaurant
- `GET /restaurants/` - List all restaurants (with pagination)
- `GET /restaurants/{restaurant_id}` - Get specific restaurant
- `PUT /restaurants/{restaurant_id}` - Update restaurant
- `DELETE /restaurants/{restaurant_id}` - Delete restaurant
- `GET /restaurants/search?cuisine={cuisine_type}` - Search by cuisine
- `GET /restaurants/active` - List only active restaurants

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.
