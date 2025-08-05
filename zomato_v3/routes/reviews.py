from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from schemas import ReviewCreate, ReviewResponse, ReviewList
from crud import review_crud

router = APIRouter()

@router.post("/orders/{order_id}/review", response_model=ReviewResponse, status_code=201)
async def create_review(
    order_id: int,
    review: ReviewCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a review for a completed order"""
    try:
        db_review = await review_crud.create_review(db, order_id, review)
        
        # Load the review with customer details
        from sqlalchemy.future import select
        from sqlalchemy.orm import selectinload
        from models import Review
        
        result = await db.execute(
            select(Review)
            .options(selectinload(Review.customer))
            .where(Review.id == db_review.id)
        )
        review_with_customer = result.scalar_one()
        
        return review_with_customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/restaurants/{restaurant_id}/reviews", response_model=ReviewList)
async def get_restaurant_reviews(
    restaurant_id: int,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get all reviews for a restaurant"""
    reviews, total = await review_crud.get_restaurant_reviews(db, restaurant_id, skip=skip, limit=limit)
    return ReviewList(
        reviews=reviews,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/customers/{customer_id}/reviews", response_model=ReviewList)
async def get_customer_reviews(
    customer_id: int,
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of items to return"),
    db: AsyncSession = Depends(get_db)
):
    """Get all reviews by a customer"""
    # This would require implementing get_customer_reviews in ReviewCRUD
    # For now, return empty list
    return ReviewList(
        reviews=[],
        total=0,
        skip=skip,
        limit=limit
    )
