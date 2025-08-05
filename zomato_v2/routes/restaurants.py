from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import RestaurantCreate, RestaurantUpdate, RestaurantResponse, RestaurantList, RestaurantWithMenu
from crud import restaurant_crud

router = APIRouter()

@router.post("/restaurants/", response_model=RestaurantResponse, status_code=201)
async def create_restaurant(
    restaurant: RestaurantCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new restaurant"""
    try:
        db_restaurant = await restaurant_crud.create_restaurant(db, restaurant)
        return db_restaurant
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/restaurants/", response_model=RestaurantList)
async def get_restaurants(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get all restaurants with pagination"""
    restaurants, total = await restaurant_crud.get_restaurants(db, skip=skip, limit=limit)
    return RestaurantList(
        restaurants=restaurants,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/restaurants/active", response_model=RestaurantList)
async def get_active_restaurants(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get only active restaurants"""
    restaurants, total = await restaurant_crud.get_restaurants(db, skip=skip, limit=limit, active_only=True)
    return RestaurantList(
        restaurants=restaurants,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/restaurants/search", response_model=RestaurantList)
async def search_restaurants(
    cuisine: str = Query(..., description="Cuisine type to search for"),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Search restaurants by cuisine type"""
    restaurants, total = await restaurant_crud.get_restaurants(
        db, skip=skip, limit=limit, cuisine_type=cuisine
    )
    return RestaurantList(
        restaurants=restaurants,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/restaurants/{restaurant_id}", response_model=RestaurantResponse)
async def get_restaurant(
    restaurant_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific restaurant by ID"""
    restaurant = await restaurant_crud.get_restaurant(db, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@router.get("/restaurants/{restaurant_id}/with-menu", response_model=RestaurantWithMenu)
async def get_restaurant_with_menu(
    restaurant_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a restaurant with all its menu items"""
    restaurant = await restaurant_crud.get_restaurant_with_menu(db, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@router.put("/restaurants/{restaurant_id}", response_model=RestaurantResponse)
async def update_restaurant(
    restaurant_id: int,
    restaurant_update: RestaurantUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a restaurant"""
    try:
        updated_restaurant = await restaurant_crud.update_restaurant(db, restaurant_id, restaurant_update)
        if not updated_restaurant:
            raise HTTPException(status_code=404, detail="Restaurant not found")
        return updated_restaurant
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/restaurants/{restaurant_id}", status_code=204)
async def delete_restaurant(
    restaurant_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a restaurant"""
    success = await restaurant_crud.delete_restaurant(db, restaurant_id)
    if not success:
        raise HTTPException(status_code=404, detail="Restaurant not found")
