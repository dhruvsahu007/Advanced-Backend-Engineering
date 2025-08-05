from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import RestaurantCreate, RestaurantUpdate, RestaurantResponse, RestaurantList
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
    cuisine: str = Query(None, description="Filter by cuisine type"),
    active_only: bool = Query(False, description="Show only active restaurants"),
    db: AsyncSession = Depends(get_db)
):
    """Get all restaurants with optional filtering"""
    restaurants, total = await restaurant_crud.get_restaurants(
        db, skip=skip, limit=limit, cuisine_type=cuisine, active_only=active_only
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
