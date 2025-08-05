from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from models import Restaurant, Customer, Order, OrderItem, Review, MenuItem
from schemas import RestaurantAnalytics, CustomerAnalytics
from typing import Optional
from decimal import Decimal

class AnalyticsCRUD:
    
    async def get_restaurant_analytics(
        self,
        db: AsyncSession,
        restaurant_id: int
    ) -> Optional[RestaurantAnalytics]:
        # Check if restaurant exists
        restaurant = await db.execute(select(Restaurant).where(Restaurant.id == restaurant_id))
        restaurant = restaurant.scalar_one_or_none()
        if not restaurant:
            return None
        
        # Total orders
        total_orders_result = await db.execute(
            select(func.count(Order.id)).where(Order.restaurant_id == restaurant_id)
        )
        total_orders = total_orders_result.scalar() or 0
        
        # Total revenue
        total_revenue_result = await db.execute(
            select(func.sum(Order.total_amount)).where(Order.restaurant_id == restaurant_id)
        )
        total_revenue = total_revenue_result.scalar() or Decimal('0.00')
        
        # Average rating and total reviews
        avg_rating_result = await db.execute(
            select(func.avg(Review.rating)).where(Review.restaurant_id == restaurant_id)
        )
        avg_rating = avg_rating_result.scalar() or 0.0
        
        total_reviews_result = await db.execute(
            select(func.count(Review.id)).where(Review.restaurant_id == restaurant_id)
        )
        total_reviews = total_reviews_result.scalar() or 0
        
        # Popular items (top 5)
        popular_items_result = await db.execute(
            select(
                MenuItem.name,
                func.sum(OrderItem.quantity).label('total_quantity'),
                func.sum(OrderItem.quantity * OrderItem.item_price).label('total_revenue')
            )
            .join(OrderItem, MenuItem.id == OrderItem.menu_item_id)
            .join(Order, OrderItem.order_id == Order.id)
            .where(Order.restaurant_id == restaurant_id)
            .group_by(MenuItem.id, MenuItem.name)
            .order_by(desc('total_quantity'))
            .limit(5)
        )
        popular_items = [
            {
                'name': item.name,
                'total_quantity': int(item.total_quantity),
                'total_revenue': float(item.total_revenue)
            }
            for item in popular_items_result.all()
        ]
        
        # Order status breakdown
        status_breakdown_result = await db.execute(
            select(
                Order.order_status,
                func.count(Order.id).label('count')
            )
            .where(Order.restaurant_id == restaurant_id)
            .group_by(Order.order_status)
        )
        order_status_breakdown = {
            str(status.order_status.value): int(status.count)
            for status in status_breakdown_result.all()
        }
        
        return RestaurantAnalytics(
            restaurant_id=restaurant_id,
            restaurant_name=restaurant.name,
            total_orders=total_orders,
            total_revenue=total_revenue,
            average_rating=round(float(avg_rating), 2),
            total_reviews=total_reviews,
            popular_items=popular_items,
            order_status_breakdown=order_status_breakdown
        )
    
    async def get_customer_analytics(
        self,
        db: AsyncSession,
        customer_id: int
    ) -> Optional[CustomerAnalytics]:
        # Check if customer exists
        customer = await db.execute(select(Customer).where(Customer.id == customer_id))
        customer = customer.scalar_one_or_none()
        if not customer:
            return None
        
        # Total orders
        total_orders_result = await db.execute(
            select(func.count(Order.id)).where(Order.customer_id == customer_id)
        )
        total_orders = total_orders_result.scalar() or 0
        
        # Total spent
        total_spent_result = await db.execute(
            select(func.sum(Order.total_amount)).where(Order.customer_id == customer_id)
        )
        total_spent = total_spent_result.scalar() or Decimal('0.00')
        
        # Average order value
        avg_order_value = total_spent / total_orders if total_orders > 0 else Decimal('0.00')
        
        # Favorite restaurant (most ordered from)
        favorite_restaurant_result = await db.execute(
            select(
                Restaurant.name,
                func.count(Order.id).label('order_count')
            )
            .join(Order, Restaurant.id == Order.restaurant_id)
            .where(Order.customer_id == customer_id)
            .group_by(Restaurant.id, Restaurant.name)
            .order_by(desc('order_count'))
            .limit(1)
        )
        favorite_restaurant_row = favorite_restaurant_result.first()
        favorite_restaurant = favorite_restaurant_row.name if favorite_restaurant_row else None
        
        # Favorite cuisine (most ordered cuisine type)
        favorite_cuisine_result = await db.execute(
            select(
                Restaurant.cuisine_type,
                func.count(Order.id).label('order_count')
            )
            .join(Order, Restaurant.id == Order.restaurant_id)
            .where(Order.customer_id == customer_id)
            .group_by(Restaurant.cuisine_type)
            .order_by(desc('order_count'))
            .limit(1)
        )
        favorite_cuisine_row = favorite_cuisine_result.first()
        favorite_cuisine = favorite_cuisine_row.cuisine_type if favorite_cuisine_row else None
        
        return CustomerAnalytics(
            customer_id=customer_id,
            customer_name=customer.name,
            total_orders=total_orders,
            total_spent=total_spent,
            average_order_value=avg_order_value,
            favorite_restaurant=favorite_restaurant,
            favorite_cuisine=favorite_cuisine
        )

# Create global instance
analytics_crud = AnalyticsCRUD()
