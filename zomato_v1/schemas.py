from pydantic import BaseModel, validator, Field
from typing import Optional
from datetime import datetime, time
import re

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
        # Remove all non-digit characters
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

class RestaurantResponse(RestaurantBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class RestaurantList(BaseModel):
    restaurants: list[RestaurantResponse]
    total: int
    skip: int
    limit: int
