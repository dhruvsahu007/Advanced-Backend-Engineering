# Zomato V2 - Restaurant-Menu System with Relationships

Extended restaurant system with menu management and proper restaurant-menu relationships.

## Features

- All features from Version 1
- Menu item management for each restaurant
- One-to-Many relationship between restaurants and menu items
- Advanced querying with relationships
- Filter menu items by dietary preferences
- Search menu items by category
- Calculate average menu price per restaurant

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

## New API Endpoints

### Menu Items
- `POST /restaurants/{restaurant_id}/menu-items/` - Add menu item to restaurant
- `GET /menu-items/` - List all menu items
- `GET /menu-items/{item_id}` - Get specific menu item
- `GET /menu-items/{item_id}/with-restaurant` - Get menu item with restaurant details
- `GET /restaurants/{restaurant_id}/menu` - Get all menu items for a restaurant
- `GET /restaurants/{restaurant_id}/with-menu` - Get restaurant with all menu items
- `PUT /menu-items/{item_id}` - Update menu item
- `DELETE /menu-items/{item_id}` - Delete menu item
- `GET /menu-items/search?category={category}&vegetarian={bool}` - Search menu items

## API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.
