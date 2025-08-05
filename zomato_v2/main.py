from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_tables
from routes.restaurants import router as restaurant_router
from routes.menu_items import router as menu_item_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Zomato V2 - Restaurant-Menu Management API",
    description="Extended restaurant system with menu management and relationships",
    version="2.0.0",
    lifespan=lifespan
)

# Include routes
app.include_router(restaurant_router, tags=["restaurants"])
app.include_router(menu_item_router, tags=["menu-items"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to Zomato V2 - Restaurant-Menu Management System",
        "version": "2.0.0",
        "docs": "/docs",
        "features": [
            "Restaurant CRUD operations",
            "Menu item management",
            "Restaurant-Menu relationships",
            "Advanced filtering and search"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
