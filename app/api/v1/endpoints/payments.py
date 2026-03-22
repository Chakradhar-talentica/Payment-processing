"""
Payment endpoints for purchase, authorize, capture, and cancel operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from decimal import Decimal
import json

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.order import Order, OrderStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.payment import (
    PurchaseRequest,
    AuthorizeRequest,
    CaptureRequest,
    CancelRequest,
    PaymentResponse,
    OrderResponse,
    TransactionResponse
)
from app.services.authorize_net import (
    process_purchase,
    process_authorize,
    process_capture,
    process_void
)
from app.core.exceptions import (
    AuthorizeNetError,
    OrderNotFoundError,
    InvalidTransactionStateError
)


router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post(
    "/purchase",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Process a purchase",
    description="Process a purchase transaction (authorize + capture in one step)."
)
async def purchase(
    request: PurchaseRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Process a purchase transaction.
    
    This is a single-step transaction where authorization and capture
    happen together. Funds are immediately captured from the customer's card.
    """
    # Create order
    order = Order(
        user_id=current_user.id,
        amount=request.amount,
        currency=request.currency,
        description=request.description,
        status=OrderStatus.PENDING
    )
    db.add(order)
    await db.flush()
    
    # Process payment with Authorize.Net
    success, response_data = process_purchase(
        amount=request.amount,
        card=request.card,
        order_id=str(order.id),
        description=request.description,
        billing=request.billing
    )
    
    # Create transaction record
    transaction = Transaction(
        order_id=order.id,
        authorize_net_transaction_id=response_data.get("transaction_id"),
        transaction_type=TransactionType.PURCHASE,
        amount=request.amount,
        status=TransactionStatus.SUCCESS if success else TransactionStatus.FAILURE,
        response_code=response_data.get("response_code"),
        response_message=response_data.get("response_message"),
        auth_code=response_data.get("auth_code"),
        avs_result_code=response_data.get("avs_result_code"),
        cvv_result_code=response_data.get("cvv_result_code"),
        error_code=response_data.get("error_code"),
        error_message=response_data.get("error_message"),
        raw_response=response_data.get("raw_response")
    )
    db.add(transaction)
    
    # Update order status
    if success:
        order.status = OrderStatus.COMPLETED
        order.authorize_net_transaction_id = response_data.get("transaction_id")
    else:
        order.status = OrderStatus.FAILED
    
    await db.commit()
    await db.refresh(order)
    await db.refresh(transaction)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Payment failed",
                "error_code": response_data.get("error_code"),
                "error_message": response_data.get("error_message")
            }
        )
    
    return PaymentResponse(
        success=True,
        message="Purchase completed successfully",
        order=OrderResponse.model_validate(order),
        transaction=TransactionResponse.model_validate(transaction)
    )


@router.post(
    "/authorize",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Authorize a payment",
    description="Authorize a payment (hold funds without capturing)."
)
async def authorize(
    request: AuthorizeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Authorize a payment.
    
    This places a hold on the customer's card for the specified amount.
    The funds must be captured later using the capture endpoint.
    """
    # Create order
    order = Order(
        user_id=current_user.id,
        amount=request.amount,
        currency=request.currency,
        description=request.description,
        status=OrderStatus.PENDING
    )
    db.add(order)
    await db.flush()
    
    # Process authorization with Authorize.Net
    success, response_data = process_authorize(
        amount=request.amount,
        card=request.card,
        order_id=str(order.id),
        description=request.description,
        billing=request.billing
    )
    
    # Create transaction record
    transaction = Transaction(
        order_id=order.id,
        authorize_net_transaction_id=response_data.get("transaction_id"),
        transaction_type=TransactionType.AUTHORIZE,
        amount=request.amount,
        status=TransactionStatus.SUCCESS if success else TransactionStatus.FAILURE,
        response_code=response_data.get("response_code"),
        response_message=response_data.get("response_message"),
        auth_code=response_data.get("auth_code"),
        avs_result_code=response_data.get("avs_result_code"),
        cvv_result_code=response_data.get("cvv_result_code"),
        error_code=response_data.get("error_code"),
        error_message=response_data.get("error_message"),
        raw_response=response_data.get("raw_response")
    )
    db.add(transaction)
    
    # Update order status
    if success:
        order.status = OrderStatus.AUTHORIZED
        order.authorize_net_transaction_id = response_data.get("transaction_id")
    else:
        order.status = OrderStatus.FAILED
    
    await db.commit()
    await db.refresh(order)
    await db.refresh(transaction)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Authorization failed",
                "error_code": response_data.get("error_code"),
                "error_message": response_data.get("error_message")
            }
        )
    
    return PaymentResponse(
        success=True,
        message="Authorization successful. Funds are on hold.",
        order=OrderResponse.model_validate(order),
        transaction=TransactionResponse.model_validate(transaction)
    )


@router.post(
    "/{order_id}/capture",
    response_model=PaymentResponse,
    summary="Capture an authorized payment",
    description="Capture funds from a previously authorized transaction."
)
async def capture(
    order_id: UUID,
    request: CaptureRequest = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Capture an authorized payment.
    
    Captures funds from a previously authorized transaction.
    Optionally specify an amount for partial capture (must be <= authorized amount).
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
    
    if not order.can_be_captured():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order cannot be captured. Current status: {order.status.value}"
        )
    
    if not order.authorize_net_transaction_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No transaction ID found for this order"
        )
    
    # Determine capture amount
    capture_amount = request.amount if request and request.amount else order.amount
    
    if capture_amount > order.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Capture amount cannot exceed authorized amount"
        )
    
    # Process capture with Authorize.Net
    success, response_data = process_capture(
        transaction_id=order.authorize_net_transaction_id,
        amount=capture_amount
    )
    
    # Create transaction record
    transaction = Transaction(
        order_id=order.id,
        authorize_net_transaction_id=response_data.get("transaction_id"),
        transaction_type=TransactionType.CAPTURE,
        amount=capture_amount,
        status=TransactionStatus.SUCCESS if success else TransactionStatus.FAILURE,
        response_code=response_data.get("response_code"),
        response_message=response_data.get("response_message"),
        auth_code=response_data.get("auth_code"),
        error_code=response_data.get("error_code"),
        error_message=response_data.get("error_message"),
        raw_response=response_data.get("raw_response")
    )
    db.add(transaction)
    
    # Update order status
    if success:
        order.status = OrderStatus.COMPLETED
    
    await db.commit()
    await db.refresh(order)
    await db.refresh(transaction)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Capture failed",
                "error_code": response_data.get("error_code"),
                "error_message": response_data.get("error_message")
            }
        )
    
    return PaymentResponse(
        success=True,
        message="Payment captured successfully",
        order=OrderResponse.model_validate(order),
        transaction=TransactionResponse.model_validate(transaction)
    )


@router.post(
    "/{order_id}/cancel",
    response_model=PaymentResponse,
    summary="Cancel/void a transaction",
    description="Cancel (void) a transaction before it has been settled."
)
async def cancel(
    order_id: UUID,
    request: CancelRequest = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Cancel (void) a transaction.
    
    Voids a transaction before it has been settled.
    Can be used on authorized or captured transactions (before settlement).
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
    
    if not order.can_be_cancelled():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order cannot be cancelled. Current status: {order.status.value}"
        )
    
    if not order.authorize_net_transaction_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No transaction ID found for this order"
        )
    
    # Process void with Authorize.Net
    success, response_data = process_void(
        transaction_id=order.authorize_net_transaction_id
    )
    
    # Create transaction record
    transaction = Transaction(
        order_id=order.id,
        authorize_net_transaction_id=response_data.get("transaction_id"),
        transaction_type=TransactionType.VOID,
        amount=order.amount,
        status=TransactionStatus.SUCCESS if success else TransactionStatus.FAILURE,
        response_code=response_data.get("response_code"),
        response_message=response_data.get("response_message"),
        error_code=response_data.get("error_code"),
        error_message=response_data.get("error_message"),
        raw_response=response_data.get("raw_response")
    )
    db.add(transaction)
    
    # Update order status
    if success:
        order.status = OrderStatus.CANCELLED
    
    await db.commit()
    await db.refresh(order)
    await db.refresh(transaction)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Cancellation failed",
                "error_code": response_data.get("error_code"),
                "error_message": response_data.get("error_message")
            }
        )
    
    return PaymentResponse(
        success=True,
        message="Transaction cancelled successfully",
        order=OrderResponse.model_validate(order),
        transaction=TransactionResponse.model_validate(transaction)
    )

