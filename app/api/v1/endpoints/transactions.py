"""
Transaction and order query endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from uuid import UUID
from typing import Optional
import math

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.order import Order, OrderStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.payment import (
    OrderResponse,
    TransactionResponse,
    PaginatedOrdersResponse,
    PaginatedTransactionsResponse
)


router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get(
    "",
    response_model=PaginatedTransactionsResponse,
    summary="List transactions",
    description="Get a paginated list of all transactions for the current user."
)
async def list_transactions(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    transaction_type: Optional[TransactionType] = Query(None, description="Filter by transaction type"),
    status: Optional[TransactionStatus] = Query(None, description="Filter by status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all transactions.
    
    Returns a paginated list of transactions for the authenticated user.
    Can be filtered by transaction type and status.
    """
    # Build base query
    query = (
        select(Transaction)
        .join(Order)
        .where(Order.user_id == current_user.id)
    )
    
    # Apply filters
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)
    if status:
        query = query.where(Transaction.status == status)
    
    # Get total count
    count_query = (
        select(func.count(Transaction.id))
        .join(Order)
        .where(Order.user_id == current_user.id)
    )
    if transaction_type:
        count_query = count_query.where(Transaction.transaction_type == transaction_type)
    if status:
        count_query = count_query.where(Transaction.status == status)
    
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(desc(Transaction.created_at)).offset(offset).limit(page_size)
    
    # Execute query
    result = await db.execute(query)
    transactions = result.scalars().all()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    
    return PaginatedTransactionsResponse(
        transactions=[TransactionResponse.model_validate(t) for t in transactions],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Get transaction details",
    description="Get detailed information about a specific transaction."
)
async def get_transaction(
    transaction_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get transaction details.
    
    Returns detailed information about a specific transaction.
    """
    result = await db.execute(
        select(Transaction)
        .join(Order)
        .where(
            Transaction.id == transaction_id,
            Order.user_id == current_user.id
        )
    )
    transaction = result.scalar_one_or_none()
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return TransactionResponse.model_validate(transaction)


# Orders endpoints
orders_router = APIRouter(prefix="/orders", tags=["Orders"])


@orders_router.get(
    "",
    response_model=PaginatedOrdersResponse,
    summary="List orders",
    description="Get a paginated list of all orders for the current user."
)
async def list_orders(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[OrderStatus] = Query(None, description="Filter by order status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all orders.
    
    Returns a paginated list of orders for the authenticated user.
    Can be filtered by order status.
    """
    # Build base query
    query = select(Order).where(Order.user_id == current_user.id)
    
    # Apply filters
    if status:
        query = query.where(Order.status == status)
    
    # Get total count
    count_query = select(func.count(Order.id)).where(Order.user_id == current_user.id)
    if status:
        count_query = count_query.where(Order.status == status)
    
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Apply pagination
    offset = (page - 1) * page_size
    query = query.order_by(desc(Order.created_at)).offset(offset).limit(page_size)
    
    # Execute query
    result = await db.execute(query)
    orders = result.scalars().all()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    
    return PaginatedOrdersResponse(
        orders=[OrderResponse.model_validate(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@orders_router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get order details",
    description="Get detailed information about a specific order including transactions."
)
async def get_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get order details.
    
    Returns detailed information about a specific order,
    including all associated transactions.
    """
    result = await db.execute(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return OrderResponse.model_validate(order)

