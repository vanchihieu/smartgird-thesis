"""
FastAPI application entry point — Smart Grid IDS inference service.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import predict, health

app = FastAPI(
    title="Smart Grid IDS API",
    description="Intrusion Detection System for Smart Grid security — ML inference endpoint",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(predict.router, prefix="/api/v1", tags=["Prediction"])
