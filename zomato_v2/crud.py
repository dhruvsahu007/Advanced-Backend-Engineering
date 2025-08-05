from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, func
from sqlalchemy.exc import IntegrityError
from models import Restaurant, MenuItem
from schemas import RestaurantCreate, RestaurantUpdate, MenuItemCreate, MenuItemUpdate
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
    
    async def get_restaurant_with_menu(self, db: AsyncSession, restaurant_id: int) -> Optional[Restaurant]:
        """Get a restaurant with all its menu items"""
        result = await db.execute(
            select(Restaurant)
            .options(selectinload(Restaurant.menu_items))
            .where(Restaurant.id == restaurant_id)
        )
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
        conditions = []
        if cuisine_type:
            conditions.append(Restaurant.cuisine_type.ilike(f"%{cuisine_type}%"))
        if active_only:
            conditions.append(Restaurant.is_active == True)
        
        if conditions:
            query = select(Restaurant).where(and_(*conditions))
        else:
            query = select(Restaurant)
        
        # Get total count
        count_query = select(func.count(Restaurant.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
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

class MenuItemCRUD:
    
    async def create_menu_item(
        self, 
        db: AsyncSession, 
        restaurant_id: int, 
        menu_item: MenuItemCreate
    ) -> MenuItem:
        """Create a new menu item for a restaurant"""
        # Check if restaurant exists
        restaurant = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
        if not restaurant.scalar_one_or_none():
            raise ValueError("Restaurant not found")
        
        db_menu_item = MenuItem(**menu_item.dict(), restaurant_id=restaurant_id)
        db.add(db_menu_item)
        await db.commit()
        await db.refresh(db_menu_item)
        return db_menu_item
    
    async def get_menu_item(self, db: AsyncSession, item_id: int) -> Optional[MenuItem]:
        """Get a menu item by ID"""
        result = await db.execute(select(MenuItem).where(MenuItem.id == item_id))
        return result.scalar_one_or_none()
    
    async def get_menu_item_with_restaurant(self, db: AsyncSession, item_id: int) -> Optional[MenuItem]:
        """Get a menu item with restaurant details"""
        result = await db.execute(
            select(MenuItem)
            .options(selectinload(MenuItem.restaurant))
            .where(MenuItem.id == item_id)
        )
        return result.scalar_one_or_none()
    
    async def get_menu_items(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        vegetarian: Optional[bool] = None,
        vegan: Optional[bool] = None,
        available_only: bool = False
    ) -> tuple[list[MenuItem], int]:
        """Get menu items with optional filtering"""
        conditions = []
        
        if category:
            conditions.append(MenuItem.category.ilike(f"%{category}%"))
        if vegetarian is not None:
            conditions.append(MenuItem.is_vegetarian == vegetarian)
        if vegan is not None:
            conditions.append(MenuItem.is_vegan == vegan)
        if available_only:
            conditions.append(MenuItem.is_available == True)
        
        if conditions:
            query = select(MenuItem).where(and_(*conditions))
        else:
            query = select(MenuItem)
        
        # Get total count
        count_query = select(func.count(MenuItem.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(MenuItem.created_at.desc())
        result = await db.execute(query)
        menu_items = result.scalars().all()
        
        return menu_items, total
    
    async def get_restaurant_menu(
        self,
        db: AsyncSession,
        restaurant_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[MenuItem], int]:
        """Get all menu items for a specific restaurant"""
        query = select(MenuItem).where(MenuItem.restaurant_id == restaurant_id)
        
        # Get total count
        count_query = select(func.count(MenuItem.id)).where(MenuItem.restaurant_id == restaurant_id)
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(MenuItem.category, MenuItem.name)
        result = await db.execute(query)
        menu_items = result.scalars().all()
        
        return menu_items, total
    
    async def update_menu_item(
        self,
        db: AsyncSession,
        item_id: int,
        menu_item_update: MenuItemUpdate
    ) -> Optional[MenuItem]:
        """Update a menu item"""
        db_menu_item = await self.get_menu_item(db, item_id)
        if not db_menu_item:
            return None
        
        update_data = menu_item_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_menu_item, field, value)
        
        await db.commit()
        await db.refresh(db_menu_item)
        return db_menu_item
    
    async def delete_menu_item(self, db: AsyncSession, item_id: int) -> bool:
        """Delete a menu item"""
        db_menu_item = await self.get_menu_item(db, item_id)
        if not db_menu_item:
            return False
        
        await db.delete(db_menu_item)
        await db.commit()
        return True

# Create global instances
restaurant_crud = RestaurantCRUD()
menu_item_crud = MenuItemCRUD()
