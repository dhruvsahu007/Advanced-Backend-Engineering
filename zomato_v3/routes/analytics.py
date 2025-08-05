from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import RestaurantAnalytics, CustomerAnalytics
from utils.business_logic import analytics_crud

router = APIRouter()

@router.get("/restaurants/{restaurant_id}/analytics", response_model=RestaurantAnalytics)
async def get_restaurant_analytics(
    restaurant_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get restaurant performance analytics"""
    analytics = await analytics_crud.get_restaurant_analytics(db, restaurant_id)
    if not analytics:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return analytics

@router.get("/customers/{customer_id}/analytics", response_model=CustomerAnalytics)
async def get_customer_analytics(
    customer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get customer order analytics"""
    analytics = await analytics_crud.get_customer_analytics(db, customer_id)
    if not analytics:
        raise HTTPException(status_code=404, detail="Customer not found")
    return analytics
