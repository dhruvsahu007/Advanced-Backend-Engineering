from pydantic import BaseModel, validator, Field
from typing import Optional, List
from datetime import datetime, time
from decimal import Decimal
import re

# Restaurant Schemas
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
    
    @validator('rating')
    def validate_rating(cls, v):
        if v is not None and (v < 0.0 or v > 5.0):
            raise ValueError('Rating must be between 0.0 and 5.0')
        return v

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

# Menu Item Schemas
class MenuItemBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    category: str = Field(..., min_length=1, max_length=50)
    is_vegetarian: Optional[bool] = False
    is_vegan: Optional[bool] = False
    is_available: Optional[bool] = True
    preparation_time: Optional[int] = Field(None, gt=0)
    
    @validator('price')
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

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
    
    @validator('price')
    def validate_price(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Price must be positive')
        return v

class MenuItemResponse(MenuItemBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class RestaurantResponse(RestaurantBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Response with relationships
class MenuItemWithRestaurant(MenuItemResponse):
    restaurant: RestaurantResponse

class RestaurantWithMenu(RestaurantResponse):
    menu_items: List[MenuItemResponse]

# List schemas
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
