"""
Refund endpoints for full and partial refunds.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from decimal import Decimal

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.order import Order, OrderStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.payment import (
    RefundRequest,
    PaymentResponse,
    OrderResponse,
    TransactionResponse
)
from app.services.authorize_net import process_refund


router = APIRouter(prefix="/refunds", tags=["Refunds"])


@router.post(
    "/{order_id}",
    response_model=PaymentResponse,
    summary="Process a refund",
    description="Process a full or partial refund for a completed order."
)
async def refund(
    order_id: UUID,
    request: RefundRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Process a refund.
    
    Refunds a completed transaction. Specify an amount for partial refund,
    or omit for full refund.
    
    Note: The last four digits of the original card are required for refunds.
    """
    # Get order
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
    
    if not order.can_be_refunded():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order cannot be refunded. Current status: {order.status.value}"
        )
    
    if not order.authorize_net_transaction_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No transaction ID found for this order"
        )
    
    # Determine refund amount
    refund_amount = request.amount if request.amount else order.remaining_amount
    
    if refund_amount > order.remaining_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Refund amount ({refund_amount}) exceeds remaining amount ({order.remaining_amount})"
        )
    
    if refund_amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refund amount must be greater than 0"
        )
    
    # Process refund with Authorize.Net
    success, response_data = process_refund(
        transaction_id=order.authorize_net_transaction_id,
        amount=refund_amount,
        last_four=request.last_four
    )
    
    # Create transaction record
    transaction = Transaction(
        order_id=order.id,
        authorize_net_transaction_id=response_data.get("transaction_id"),
        transaction_type=TransactionType.REFUND,
        amount=refund_amount,
        status=TransactionStatus.SUCCESS if success else TransactionStatus.FAILURE,
        response_code=response_data.get("response_code"),
        response_message=response_data.get("response_message"),
        auth_code=response_data.get("auth_code"),
        error_code=response_data.get("error_code"),
        error_message=response_data.get("error_message"),
        raw_response=response_data.get("raw_response")
    )
    db.add(transaction)
    
    # Update order status and refunded amount
    if success:
        order.refunded_amount = Decimal(str(order.refunded_amount or 0)) + refund_amount
        
        # Determine if fully or partially refunded
        if order.refunded_amount >= order.amount:
            order.status = OrderStatus.REFUNDED
        else:
            order.status = OrderStatus.PARTIALLY_REFUNDED
    
    await db.commit()
    await db.refresh(order)
    await db.refresh(transaction)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Refund failed",
                "error_code": response_data.get("error_code"),
                "error_message": response_data.get("error_message")
            }
        )
    
    return PaymentResponse(
        success=True,
        message=f"Refund of ${refund_amount} processed successfully",
        order=OrderResponse.model_validate(order),
        transaction=TransactionResponse.model_validate(transaction)
    )


@router.post(
    "/{order_id}/full",
    response_model=PaymentResponse,
    summary="Process a full refund",
    description="Process a full refund for the entire order amount."
)
async def full_refund(
    order_id: UUID,
    request: RefundRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Process a full refund.
    
    Refunds the entire remaining amount of the order.
    """
    # Get order to determine remaining amount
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
    
    # Set amount to remaining amount for full refund
    request.amount = order.remaining_amount
    
    # Delegate to the main refund endpoint logic
    return await refund(order_id, request, db, current_user)


@router.post(
    "/{order_id}/partial",
    response_model=PaymentResponse,
    summary="Process a partial refund",
    description="Process a partial refund for a specific amount."
)
async def partial_refund(
    order_id: UUID,
    request: RefundRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Process a partial refund.
    
    Refunds a specific amount that is less than the total order amount.
    """
    if not request.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount is required for partial refund"
        )
    
    # Delegate to the main refund endpoint
    return await refund(order_id, request, db, current_user)

