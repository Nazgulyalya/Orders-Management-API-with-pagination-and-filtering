from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date

from .database import engine, get_db, init_db
from .models import Base, Order, OrderStatus
from .schemas import OrderCreate, OrderResponse, OrderUpdate


# Create FastAPI app
app = FastAPI(
    title="Order Management API",
    description="API for managing orders",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()


@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new order.
    
    - **customer_name**: Name of the customer
    - **product_name**: Name of the product
    - **amount**: Order amount (must be > 0)
    - **status**: Order status (pending/processing/completed/cancelled)
    - **order_date**: Date when order was placed
    """
    db_order = Order(
        customer_name=order.customer_name,
        product_name=order.product_name,
        amount=order.amount,
        status=order.status,
        order_date=order.order_date,
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


@app.get("/orders", response_model=List[OrderResponse])
def get_orders(
    db: Session = Depends(get_db)
):
    """
    Get all orders.
    
    Returns a list of all orders in the database.
    """
    orders = db.query(Order).all()
    return orders


@app.get("/orders/{id}", response_model=OrderResponse)
def get_order(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Get a single order by ID.
    
    - **id**: Order ID
    """
    order = db.query(Order).filter(Order.id == id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail=f"Order with id {id} not found")
    
    return order


@app.put("/orders/{id}", response_model=OrderResponse)
def update_order(
    id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing order.
    
    - **id**: Order ID
    - **customer_name**: Name of the customer (optional)
    - **product_name**: Name of the product (optional)
    - **amount**: Order amount (optional, must be > 0)
    - **status**: Order status (optional)
    - **order_date**: Date when order was placed (optional)
    """
    order = db.query(Order).filter(Order.id == id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail=f"Order with id {id} not found")
    
    # Update only provided fields
    update_data = order_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(order, field, value)
    
    db.commit()
    db.refresh(order)
    return order


@app.delete("/orders/{id}", status_code=204)
def delete_order(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Delete an order by ID.
    
    - **id**: Order ID
    """
    order = db.query(Order).filter(Order.id == id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail=f"Order with id {id} not found")
    
    db.delete(order)
    db.commit()
    return None


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
