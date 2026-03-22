"""
API v1 router configuration.
"""
from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.payments import router as payments_router
from app.api.v1.endpoints.refunds import router as refunds_router
from app.api.v1.endpoints.transactions import router as transactions_router
from app.api.v1.endpoints.transactions import orders_router


# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include all endpoint routers
api_router.include_router(auth_router)
api_router.include_router(payments_router)
api_router.include_router(refunds_router)
api_router.include_router(transactions_router)
api_router.include_router(orders_router)

