from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_tables
from routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Zomato V1 - Restaurant Management API",
    description="A basic restaurant listing system with CRUD operations",
    version="1.0.0",
    lifespan=lifespan
)

# Include routes
app.include_router(router, tags=["restaurants"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to Zomato V1 - Restaurant Management System",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
