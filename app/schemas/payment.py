"""
Pydantic schemas for payment-related operations.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, field_validator
import re


class CardInfo(BaseModel):
    """Credit card information schema."""
    card_number: str = Field(
        ...,
        min_length=13,
        max_length=19,
        description="Credit card number"
    )
    expiration_date: str = Field(
        ...,
        pattern=r"^\d{4}$",
        description="Expiration date in MMYY format"
    )
    cvv: str = Field(
        ...,
        min_length=3,
        max_length=4,
        description="Card security code (CVV/CVC)"
    )
    
    @field_validator('card_number')
    @classmethod
    def validate_card_number(cls, v: str) -> str:
        """Remove spaces and validate card number format."""
        v = v.replace(" ", "").replace("-", "")
        if not v.isdigit():
            raise ValueError("Card number must contain only digits")
        return v
    
    @field_validator('expiration_date')
    @classmethod
    def validate_expiration_date(cls, v: str) -> str:
        """Validate expiration date format."""
        if not re.match(r"^\d{4}$", v):
            raise ValueError("Expiration date must be in MMYY format")
        month = int(v[:2])
        if month < 1 or month > 12:
            raise ValueError("Invalid month in expiration date")
        return v


class BillingAddress(BaseModel):
    """Billing address schema."""
    first_name: str = Field(..., max_length=50)
    last_name: str = Field(..., max_length=50)
    address: Optional[str] = Field(None, max_length=60)
    city: Optional[str] = Field(None, max_length=40)
    state: Optional[str] = Field(None, max_length=40)
    zip_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field("US", max_length=60)


class PurchaseRequest(BaseModel):
    """Schema for purchase (auth + capture) request."""
    amount: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Transaction amount"
    )
    card: CardInfo
    billing: Optional[BillingAddress] = None
    description: Optional[str] = Field(None, max_length=255)
    currency: str = Field("USD", max_length=3)
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        """Validate amount is positive and has correct precision."""
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return round(v, 2)


class AuthorizeRequest(BaseModel):
    """Schema for authorize-only request."""
    amount: Decimal = Field(
        ...,
        gt=0,
        decimal_places=2,
        description="Amount to authorize"
    )
    card: CardInfo
    billing: Optional[BillingAddress] = None
    description: Optional[str] = Field(None, max_length=255)
    currency: str = Field("USD", max_length=3)
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return round(v, 2)


class CaptureRequest(BaseModel):
    """Schema for capture request."""
    amount: Optional[Decimal] = Field(
        None,
        gt=0,
        decimal_places=2,
        description="Amount to capture (optional, defaults to full authorized amount)"
    )


class CancelRequest(BaseModel):
    """Schema for cancel/void request."""
    reason: Optional[str] = Field(None, max_length=255, description="Cancellation reason")


class RefundRequest(BaseModel):
    """Schema for refund request."""
    amount: Optional[Decimal] = Field(
        None,
        gt=0,
        decimal_places=2,
        description="Amount to refund (optional for full refund)"
    )
    reason: Optional[str] = Field(None, max_length=255, description="Refund reason")
    last_four: str = Field(
        ...,
        min_length=4,
        max_length=4,
        description="Last four digits of the card used"
    )


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: UUID
    order_id: UUID
    transaction_type: str
    amount: Decimal
    status: str
    authorize_net_transaction_id: Optional[str] = None
    response_code: Optional[str] = None
    response_message: Optional[str] = None
    auth_code: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    """Schema for order response."""
    id: UUID
    user_id: UUID
    amount: Decimal
    currency: str
    description: Optional[str] = None
    status: str
    refunded_amount: Decimal
    authorize_net_transaction_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    transactions: List[TransactionResponse] = []
    
    class Config:
        from_attributes = True


class PaymentResponse(BaseModel):
    """Schema for payment operation response."""
    success: bool
    message: str
    order: Optional[OrderResponse] = None
    transaction: Optional[TransactionResponse] = None


class PaginatedOrdersResponse(BaseModel):
    """Schema for paginated orders list."""
    orders: List[OrderResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class PaginatedTransactionsResponse(BaseModel):
    """Schema for paginated transactions list."""
    transactions: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

