from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import CustomerCreate, CustomerUpdate, CustomerResponse, CustomerList
from crud import customer_crud

router = APIRouter()

@router.post("/customers/", response_model=CustomerResponse, status_code=201)
async def create_customer(
    customer: CustomerCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new customer"""
    try:
        db_customer = await customer_crud.create_customer(db, customer)
        return db_customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/customers/", response_model=CustomerList)
async def get_customers(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    active_only: bool = Query(False, description="Show only active customers"),
    db: AsyncSession = Depends(get_db)
):
    """Get all customers with optional filtering"""
    customers, total = await customer_crud.get_customers(
        db, skip=skip, limit=limit, active_only=active_only
    )
    return CustomerList(
        customers=customers,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/customers/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific customer by ID"""
    customer = await customer_crud.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.put("/customers/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a customer"""
    try:
        updated_customer = await customer_crud.update_customer(db, customer_id, customer_update)
        if not updated_customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return updated_customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/customers/{customer_id}", status_code=204)
async def delete_customer(
    customer_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a customer (soft delete by setting is_active to False)"""
    customer = await customer_crud.get_customer(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Soft delete by setting is_active to False
    updated_customer = await customer_crud.update_customer(
        db, customer_id, CustomerUpdate(is_active=False)
    )
    if not updated_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
