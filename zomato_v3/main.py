from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_tables
from routes.restaurants import router as restaurant_router
from routes.menu_items import router as menu_item_router
from routes.customers import router as customer_router
from routes.orders import router as order_router
from routes.reviews import router as review_router
from routes.analytics import router as analytics_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Zomato V3 - Complete Food Delivery System",
    description="A complete food delivery ecosystem with customers, orders, reviews, and analytics",
    version="3.0.0",
    lifespan=lifespan
)

# Include routes
app.include_router(restaurant_router, tags=["restaurants"])
app.include_router(menu_item_router, tags=["menu-items"])
app.include_router(customer_router, tags=["customers"])
app.include_router(order_router, tags=["orders"])
app.include_router(review_router, tags=["reviews"])
app.include_router(analytics_router, tags=["analytics"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to Zomato V3 - Complete Food Delivery System",
        "version": "3.0.0",
        "docs": "/docs",
        "features": [
            "Restaurant management",
            "Menu item management",
            "Customer management",
            "Order placement and tracking",
            "Review and rating system",
            "Analytics and insights",
            "Complex multi-table relationships"
        ],
        "order_status_workflow": [
            "placed",
            "confirmed", 
            "preparing",
            "out_for_delivery",
            "delivered",
            "cancelled"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
