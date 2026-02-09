from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, Field
from .models import OrderStatus


class OrderBase(BaseModel):
    """Base schema with common Order fields"""
    customer_name: str = Field(..., min_length=1, max_length=255)
    product_name: str = Field(..., min_length=1, max_length=255)
    amount: float = Field(..., gt=0)
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    order_date: date


class OrderCreate(OrderBase):
    """Schema for creating new orders"""
    pass


class OrderUpdate(BaseModel):
    """Schema for updating orders"""
    customer_name: Optional[str] = Field(None, min_length=1, max_length=255)
    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    amount: Optional[float] = Field(None, gt=0)
    status: Optional[OrderStatus] = None
    order_date: Optional[date] = None

    class Config:
        from_attributes = True


class OrderResponse(OrderBase):
    """Schema for order responses from API"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """Schema for paginated list of orders"""
    items: List[OrderResponse]
    total: int = Field(..., ge=0)
    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1)

    class Config:
        from_attributes = True
