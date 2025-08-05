from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import MenuItemCreate, MenuItemUpdate, MenuItemResponse, MenuItemList
from crud import menu_item_crud
from typing import Optional

router = APIRouter()

@router.post("/restaurants/{restaurant_id}/menu-items/", response_model=MenuItemResponse, status_code=201)
async def create_menu_item(
    restaurant_id: int,
    menu_item: MenuItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a menu item to a restaurant"""
    try:
        db_menu_item = await menu_item_crud.create_menu_item(db, restaurant_id, menu_item)
        return db_menu_item
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/menu-items/", response_model=MenuItemList)
async def get_menu_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    category: Optional[str] = Query(None, description="Filter by category"),
    vegetarian: Optional[bool] = Query(None, description="Filter by vegetarian"),
    available_only: bool = Query(False, description="Show only available items"),
    db: AsyncSession = Depends(get_db)
):
    """Get all menu items with optional filtering"""
    menu_items, total = await menu_item_crud.get_menu_items(
        db, skip=skip, limit=limit, category=category, 
        vegetarian=vegetarian, available_only=available_only
    )
    return MenuItemList(
        menu_items=menu_items,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/menu-items/{item_id}", response_model=MenuItemResponse)
async def get_menu_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific menu item by ID"""
    menu_item = await menu_item_crud.get_menu_item(db, item_id)
    if not menu_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return menu_item

@router.put("/menu-items/{item_id}", response_model=MenuItemResponse)
async def update_menu_item(
    item_id: int,
    menu_item_update: MenuItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a menu item"""
    updated_menu_item = await menu_item_crud.update_menu_item(db, item_id, menu_item_update)
    if not updated_menu_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return updated_menu_item
