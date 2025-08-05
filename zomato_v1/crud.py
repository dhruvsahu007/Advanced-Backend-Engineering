from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError
from models import Restaurant
from schemas import RestaurantCreate, RestaurantUpdate
from typing import Optional

class RestaurantCRUD:
    
    async def create_restaurant(self, db: AsyncSession, restaurant: RestaurantCreate) -> Restaurant:
        """Create a new restaurant"""
        try:
            db_restaurant = Restaurant(**restaurant.dict())
            db.add(db_restaurant)
            await db.commit()
            await db.refresh(db_restaurant)
            return db_restaurant
        except IntegrityError:
            await db.rollback()
            raise ValueError("Restaurant with this name already exists")
    
    async def get_restaurant(self, db: AsyncSession, restaurant_id: int) -> Optional[Restaurant]:
        """Get a restaurant by ID"""
        result = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
        return result.scalar_one_or_none()
    
    async def get_restaurants(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100,
        cuisine_type: Optional[str] = None,
        active_only: bool = False
    ) -> tuple[list[Restaurant], int]:
        """Get restaurants with optional filtering"""
        # Build query conditions
        conditions = []
        if cuisine_type:
            conditions.append(Restaurant.cuisine_type.ilike(f"%{cuisine_type}%"))
        if active_only:
            conditions.append(Restaurant.is_active == True)
        
        # Build base query
        if conditions:
            query = select(Restaurant).where(and_(*conditions))
        else:
            query = select(Restaurant)
        
        # Get total count
        count_query = select(Restaurant.id)
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = len(count_result.all())
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(Restaurant.created_at.desc())
        result = await db.execute(query)
        restaurants = result.scalars().all()
        
        return restaurants, total
    
    async def update_restaurant(
        self, 
        db: AsyncSession, 
        restaurant_id: int, 
        restaurant_update: RestaurantUpdate
    ) -> Optional[Restaurant]:
        """Update a restaurant"""
        db_restaurant = await self.get_restaurant(db, restaurant_id)
        if not db_restaurant:
            return None
        
        # Update only provided fields
        update_data = restaurant_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_restaurant, field, value)
        
        try:
            await db.commit()
            await db.refresh(db_restaurant)
            return db_restaurant
        except IntegrityError:
            await db.rollback()
            raise ValueError("Restaurant with this name already exists")
    
    async def delete_restaurant(self, db: AsyncSession, restaurant_id: int) -> bool:
        """Delete a restaurant"""
        db_restaurant = await self.get_restaurant(db, restaurant_id)
        if not db_restaurant:
            return False
        
        await db.delete(db_restaurant)
        await db.commit()
        return True
    
    async def search_restaurants_by_cuisine(
        self, 
        db: AsyncSession, 
        cuisine_type: str,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Restaurant], int]:
        """Search restaurants by cuisine type"""
        return await self.get_restaurants(
            db, 
            skip=skip, 
            limit=limit, 
            cuisine_type=cuisine_type
        )
    
    async def get_active_restaurants(
        self, 
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Restaurant], int]:
        """Get only active restaurants"""
        return await self.get_restaurants(
            db, 
            skip=skip, 
            limit=limit, 
            active_only=True
        )

# Create global instance
restaurant_crud = RestaurantCRUD()
