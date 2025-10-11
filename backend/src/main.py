"""FastAPI application entry point for Fuel Tracker MVP."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

# Create FastAPI app
app = FastAPI(
    title="Fuel Tracker API",
    description="API for tracking fuel consumption and costs",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "fuel-tracker-backend"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Fuel Tracker API",
        "docs": "/docs",
        "health": "/health",
    }
