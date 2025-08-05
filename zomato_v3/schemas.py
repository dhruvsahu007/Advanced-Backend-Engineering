from pydantic import BaseModel, validator, Field, EmailStr
from typing import Optional, List
from datetime import datetime, time
from decimal import Decimal
from models import OrderStatus
import re

# Restaurant Schemas (same as V2)
class RestaurantBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    cuisine_type: str = Field(..., min_length=1, max_length=50)
    address: str = Field(..., min_length=1)
    phone_number: str = Field(..., min_length=10, max_length=15)
    rating: Optional[float] = Field(default=0.0, ge=0.0, le=5.0)
    is_active: Optional[bool] = True
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        phone = re.sub(r'\D', '', v)
        if len(phone) < 10 or len(phone) > 15:
            raise ValueError('Phone number must be between 10-15 digits')
        return phone

class RestaurantCreate(RestaurantBase):
    pass

class RestaurantUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    cuisine_type: Optional[str] = Field(None, min_length=1, max_length=50)
    address: Optional[str] = Field(None, min_length=1)
    phone_number: Optional[str] = Field(None, min_length=10, max_length=15)
    rating: Optional[float] = Field(None, ge=0.0, le=5.0)
    is_active: Optional[bool] = None
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        if v is not None:
            phone = re.sub(r'\D', '', v)
            if len(phone) < 10 or len(phone) > 15:
                raise ValueError('Phone number must be between 10-15 digits')
            return phone
        return v

class RestaurantResponse(RestaurantBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Menu Item Schemas (same as V2)
class MenuItemBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    category: str = Field(..., min_length=1, max_length=50)
    is_vegetarian: Optional[bool] = False
    is_vegan: Optional[bool] = False
    is_available: Optional[bool] = True
    preparation_time: Optional[int] = Field(None, gt=0)

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    is_vegetarian: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_available: Optional[bool] = None
    preparation_time: Optional[int] = Field(None, gt=0)

class MenuItemResponse(MenuItemBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Customer Schemas
class CustomerBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: str = Field(..., min_length=10, max_length=15)
    address: str = Field(..., min_length=5)
    is_active: Optional[bool] = True
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        phone = re.sub(r'\D', '', v)
        if len(phone) < 10 or len(phone) > 15:
            raise ValueError('Phone number must be between 10-15 digits')
        return phone

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = Field(None, min_length=10, max_length=15)
    address: Optional[str] = Field(None, min_length=5)
    is_active: Optional[bool] = None
    
    @validator('phone_number')
    def validate_phone_number(cls, v):
        if v is not None:
            phone = re.sub(r'\D', '', v)
            if len(phone) < 10 or len(phone) > 15:
                raise ValueError('Phone number must be between 10-15 digits')
            return phone
        return v

class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Order Item Schemas
class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int = Field(..., gt=0)
    special_requests: Optional[str] = None

class OrderItemResponse(BaseModel):
    id: int
    menu_item_id: int
    quantity: int
    item_price: Decimal
    special_requests: Optional[str] = None
    menu_item: MenuItemResponse
    
    class Config:
        from_attributes = True

# Order Schemas
class OrderCreate(BaseModel):
    restaurant_id: int
    delivery_address: str = Field(..., min_length=5)
    special_instructions: Optional[str] = None
    order_items: List[OrderItemCreate] = Field(..., min_items=1)

class OrderStatusUpdate(BaseModel):
    order_status: OrderStatus
    delivery_time: Optional[datetime] = None

class OrderResponse(BaseModel):
    id: int
    customer_id: int
    restaurant_id: int
    order_status: OrderStatus
    total_amount: Decimal
    delivery_address: str
    special_instructions: Optional[str] = None
    order_date: datetime
    delivery_time: Optional[datetime] = None
    customer: CustomerResponse
    restaurant: RestaurantResponse
    order_items: List[OrderItemResponse]
    
    class Config:
        from_attributes = True

# Review Schemas
class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class ReviewResponse(BaseModel):
    id: int
    customer_id: int
    restaurant_id: int
    order_id: int
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    customer: CustomerResponse
    
    class Config:
        from_attributes = True

# Analytics Schemas
class RestaurantAnalytics(BaseModel):
    restaurant_id: int
    restaurant_name: str
    total_orders: int
    total_revenue: Decimal
    average_rating: float
    total_reviews: int
    popular_items: List[dict]
    order_status_breakdown: dict

class CustomerAnalytics(BaseModel):
    customer_id: int
    customer_name: str
    total_orders: int
    total_spent: Decimal
    average_order_value: Decimal
    favorite_restaurant: Optional[str]
    favorite_cuisine: Optional[str]

# List Schemas
class RestaurantList(BaseModel):
    restaurants: List[RestaurantResponse]
    total: int
    skip: int
    limit: int

class MenuItemList(BaseModel):
    menu_items: List[MenuItemResponse]
    total: int
    skip: int
    limit: int

class CustomerList(BaseModel):
    customers: List[CustomerResponse]
    total: int
    skip: int
    limit: int

class OrderList(BaseModel):
    orders: List[OrderResponse]
    total: int
    skip: int
    limit: int

class ReviewList(BaseModel):
    reviews: List[ReviewResponse]
    total: int
    skip: int
    limit: int
