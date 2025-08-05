from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import OrderCreate, OrderStatusUpdate, OrderResponse, OrderList
from crud import order_crud
from models import OrderStatus

router = APIRouter()

@router.post("/customers/{customer_id}/orders/", response_model=OrderResponse, status_code=201)
async def place_order(
    customer_id: int,
    order: OrderCreate,
    db: AsyncSession = Depends(get_db)
):
    """Place a new order for a customer"""
    try:
        db_order = await order_crud.create_order(db, customer_id, order)
        return db_order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get order details with full information"""
    order = await order_crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.put("/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update order status"""
    updated_order = await order_crud.update_order_status(db, order_id, status_update)
    if not updated_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return updated_order

@router.get("/customers/{customer_id}/orders", response_model=OrderList)
async def get_customer_orders(
    customer_id: int,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get customer's order history"""
    orders, total = await order_crud.get_customer_orders(db, customer_id, skip=skip, limit=limit)
    return OrderList(
        orders=orders,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/restaurants/{restaurant_id}/orders", response_model=OrderList)
async def get_restaurant_orders(
    restaurant_id: int,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    status: OrderStatus = Query(None, description="Filter by order status"),
    db: AsyncSession = Depends(get_db)
):
    """Get restaurant's orders"""
    # This would require implementing get_restaurant_orders in OrderCRUD
    # For now, return empty list
    return OrderList(
        orders=[],
        total=0,
        skip=skip,
        limit=limit
    )
