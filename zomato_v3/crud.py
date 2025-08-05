from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, func, desc
from sqlalchemy.exc import IntegrityError
from models import Restaurant, MenuItem, Customer, Order, OrderItem, Review, OrderStatus
from schemas import (
    RestaurantCreate, RestaurantUpdate, MenuItemCreate, MenuItemUpdate,
    CustomerCreate, CustomerUpdate, OrderCreate, OrderStatusUpdate, ReviewCreate
)
from typing import Optional, List
from decimal import Decimal

class RestaurantCRUD:
    
    async def create_restaurant(self, db: AsyncSession, restaurant: RestaurantCreate) -> Restaurant:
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
        conditions = []
        if cuisine_type:
            conditions.append(Restaurant.cuisine_type.ilike(f"%{cuisine_type}%"))
        if active_only:
            conditions.append(Restaurant.is_active == True)
        
        if conditions:
            query = select(Restaurant).where(and_(*conditions))
        else:
            query = select(Restaurant)
        
        count_query = select(func.count(Restaurant.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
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
        restaurant = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
        if not restaurant.scalar_one_or_none():
            raise ValueError("Restaurant not found")
        
        db_menu_item = MenuItem(**menu_item.dict(), restaurant_id=restaurant_id)
        db.add(db_menu_item)
        await db.commit()
        await db.refresh(db_menu_item)
        return db_menu_item
    
    async def get_menu_item(self, db: AsyncSession, item_id: int) -> Optional[MenuItem]:
        result = await db.execute(select(MenuItem).where(MenuItem.id == item_id))
        return result.scalar_one_or_none()
    
    async def get_menu_items(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        vegetarian: Optional[bool] = None,
        available_only: bool = False
    ) -> tuple[list[MenuItem], int]:
        conditions = []
        
        if category:
            conditions.append(MenuItem.category.ilike(f"%{category}%"))
        if vegetarian is not None:
            conditions.append(MenuItem.is_vegetarian == vegetarian)
        if available_only:
            conditions.append(MenuItem.is_available == True)
        
        if conditions:
            query = select(MenuItem).where(and_(*conditions))
        else:
            query = select(MenuItem)
        
        count_query = select(func.count(MenuItem.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        query = query.offset(skip).limit(limit).order_by(MenuItem.created_at.desc())
        result = await db.execute(query)
        menu_items = result.scalars().all()
        
        return menu_items, total

class CustomerCRUD:
    
    async def create_customer(self, db: AsyncSession, customer: CustomerCreate) -> Customer:
        try:
            db_customer = Customer(**customer.dict())
            db.add(db_customer)
            await db.commit()
            await db.refresh(db_customer)
            return db_customer
        except IntegrityError:
            await db.rollback()
            raise ValueError("Customer with this email already exists")
    
    async def get_customer(self, db: AsyncSession, customer_id: int) -> Optional[Customer]:
        result = await db.execute(select(Customer).where(Customer.id == customer_id))
        return result.scalar_one_or_none()
    
    async def get_customers(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False
    ) -> tuple[list[Customer], int]:
        conditions = []
        if active_only:
            conditions.append(Customer.is_active == True)
        
        if conditions:
            query = select(Customer).where(and_(*conditions))
        else:
            query = select(Customer)
        
        count_query = select(func.count(Customer.id))
        if conditions:
            count_query = count_query.where(and_(*conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        query = query.offset(skip).limit(limit).order_by(Customer.created_at.desc())
        result = await db.execute(query)
        customers = result.scalars().all()
        
        return customers, total
    
    async def update_customer(
        self,
        db: AsyncSession,
        customer_id: int,
        customer_update: CustomerUpdate
    ) -> Optional[Customer]:
        db_customer = await self.get_customer(db, customer_id)
        if not db_customer:
            return None
        
        update_data = customer_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_customer, field, value)
        
        try:
            await db.commit()
            await db.refresh(db_customer)
            return db_customer
        except IntegrityError:
            await db.rollback()
            raise ValueError("Customer with this email already exists")

class OrderCRUD:
    
    async def create_order(
        self,
        db: AsyncSession,
        customer_id: int,
        order: OrderCreate
    ) -> Order:
        # Verify customer exists
        customer = await db.execute(select(Customer).where(Customer.id == customer_id))
        if not customer.scalar_one_or_none():
            raise ValueError("Customer not found")
        
        # Verify restaurant exists
        restaurant = await db.execute(select(Restaurant).where(Restaurant.id == order.restaurant_id))
        if not restaurant.scalar_one_or_none():
            raise ValueError("Restaurant not found")
        
        # Calculate total amount
        total_amount = Decimal('0.00')
        order_items_data = []
        
        for item in order.order_items:
            menu_item = await db.execute(select(MenuItem).where(MenuItem.id == item.menu_item_id))
            menu_item = menu_item.scalar_one_or_none()
            if not menu_item:
                raise ValueError(f"Menu item {item.menu_item_id} not found")
            if not menu_item.is_available:
                raise ValueError(f"Menu item {menu_item.name} is not available")
            
            item_total = menu_item.price * item.quantity
            total_amount += item_total
            
            order_items_data.append({
                'menu_item_id': item.menu_item_id,
                'quantity': item.quantity,
                'item_price': menu_item.price,
                'special_requests': item.special_requests
            })
        
        # Create order
        db_order = Order(
            customer_id=customer_id,
            restaurant_id=order.restaurant_id,
            total_amount=total_amount,
            delivery_address=order.delivery_address,
            special_instructions=order.special_instructions
        )
        db.add(db_order)
        await db.flush()  # To get the order ID
        
        # Create order items
        for item_data in order_items_data:
            order_item = OrderItem(order_id=db_order.id, **item_data)
            db.add(order_item)
        
        await db.commit()
        await db.refresh(db_order)
        
        # Load relationships
        result = await db.execute(
            select(Order)
            .options(
                selectinload(Order.customer),
                selectinload(Order.restaurant),
                selectinload(Order.order_items).selectinload(OrderItem.menu_item)
            )
            .where(Order.id == db_order.id)
        )
        return result.scalar_one()
    
    async def get_order(self, db: AsyncSession, order_id: int) -> Optional[Order]:
        result = await db.execute(
            select(Order)
            .options(
                selectinload(Order.customer),
                selectinload(Order.restaurant),
                selectinload(Order.order_items).selectinload(OrderItem.menu_item)
            )
            .where(Order.id == order_id)
        )
        return result.scalar_one_or_none()
    
    async def update_order_status(
        self,
        db: AsyncSession,
        order_id: int,
        status_update: OrderStatusUpdate
    ) -> Optional[Order]:
        db_order = await self.get_order(db, order_id)
        if not db_order:
            return None
        
        db_order.order_status = status_update.order_status
        if status_update.delivery_time:
            db_order.delivery_time = status_update.delivery_time
        
        await db.commit()
        await db.refresh(db_order)
        return await self.get_order(db, order_id)
    
    async def get_customer_orders(
        self,
        db: AsyncSession,
        customer_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Order], int]:
        query = select(Order).where(Order.customer_id == customer_id)
        
        count_query = select(func.count(Order.id)).where(Order.customer_id == customer_id)
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        query = (query
                .options(
                    selectinload(Order.customer),
                    selectinload(Order.restaurant),
                    selectinload(Order.order_items).selectinload(OrderItem.menu_item)
                )
                .offset(skip)
                .limit(limit)
                .order_by(Order.order_date.desc()))
        
        result = await db.execute(query)
        orders = result.scalars().all()
        
        return orders, total

class ReviewCRUD:
    
    async def create_review(
        self,
        db: AsyncSession,
        order_id: int,
        review: ReviewCreate
    ) -> Review:
        # Get order and verify it's completed
        order = await db.execute(
            select(Order)
            .options(selectinload(Order.customer))
            .where(Order.id == order_id)
        )
        order = order.scalar_one_or_none()
        if not order:
            raise ValueError("Order not found")
        if order.order_status != OrderStatus.DELIVERED:
            raise ValueError("Can only review completed orders")
        
        # Check if review already exists
        existing_review = await db.execute(select(Review).where(Review.order_id == order_id))
        if existing_review.scalar_one_or_none():
            raise ValueError("Review already exists for this order")
        
        db_review = Review(
            customer_id=order.customer_id,
            restaurant_id=order.restaurant_id,
            order_id=order_id,
            rating=review.rating,
            comment=review.comment
        )
        db.add(db_review)
        await db.commit()
        await db.refresh(db_review)
        
        # Update restaurant average rating
        await self._update_restaurant_rating(db, order.restaurant_id)
        
        return db_review
    
    async def _update_restaurant_rating(self, db: AsyncSession, restaurant_id: int):
        # Calculate average rating
        result = await db.execute(
            select(func.avg(Review.rating))
            .where(Review.restaurant_id == restaurant_id)
        )
        avg_rating = result.scalar() or 0.0
        
        # Update restaurant
        restaurant = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
        restaurant = restaurant.scalar_one_or_none()
        if restaurant:
            restaurant.rating = round(float(avg_rating), 2)
            await db.commit()
    
    async def get_restaurant_reviews(
        self,
        db: AsyncSession,
        restaurant_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[list[Review], int]:
        query = select(Review).where(Review.restaurant_id == restaurant_id)
        
        count_query = select(func.count(Review.id)).where(Review.restaurant_id == restaurant_id)
        count_result = await db.execute(count_query)
        total = count_result.scalar()
        
        query = (query
                .options(selectinload(Review.customer))
                .offset(skip)
                .limit(limit)
                .order_by(Review.created_at.desc()))
        
        result = await db.execute(query)
        reviews = result.scalars().all()
        
        return reviews, total

# Create global instances
restaurant_crud = RestaurantCRUD()
menu_item_crud = MenuItemCRUD()
customer_crud = CustomerCRUD()
order_crud = OrderCRUD()
review_crud = ReviewCRUD()
