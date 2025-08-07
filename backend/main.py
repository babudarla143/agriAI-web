# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.advice_routes import router as advice_router
from routes.location_router import router as location_router  # ✅ Import added
from database import engine, Base  # Make sure Base is imported from your models

Base.metadata.create_all(bind=engine)


# Initialize FastAPI app
app = FastAPI(title="Advice API", version="1.0.0")

# CORS middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000" , "http://localhost:3001"],  # Change this to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(advice_router, prefix="/api/advice", tags=["Advice"])
app.include_router(location_router, prefix="/location", tags=["Location"]) 

# Run command (for development)
# uvicorn backend.main:app --reload
