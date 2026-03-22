"""
Order model for tracking customer orders.
"""
import uuid
import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, String, DateTime, Numeric, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.session import Base


class OrderStatus(str, enum.Enum):
    """Enum for order status."""
    PENDING = "pending"
    AUTHORIZED = "authorized"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"
    FAILED = "failed"


class Order(Base):
    """Order model representing customer purchases."""
    
    __tablename__ = "orders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Order details
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    description = Column(Text, nullable=True)
    
    # Status tracking
    status = Column(
        Enum(OrderStatus),
        default=OrderStatus.PENDING,
        nullable=False
    )
    
    # Refund tracking
    refunded_amount = Column(Numeric(10, 2), default=Decimal("0.00"))
    
    # Authorize.Net reference
    authorize_net_transaction_id = Column(String(50), nullable=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="orders")
    transactions = relationship(
        "Transaction",
        back_populates="order",
        lazy="selectin",
        order_by="Transaction.created_at.desc()"
    )
    
    def __repr__(self):
        return f"<Order(id={self.id}, amount={self.amount}, status={self.status})>"
    
    @property
    def remaining_amount(self) -> Decimal:
        """Calculate remaining amount after refunds."""
        return Decimal(str(self.amount)) - Decimal(str(self.refunded_amount or 0))
    
    def can_be_captured(self) -> bool:
        """Check if order can be captured."""
        return self.status == OrderStatus.AUTHORIZED
    
    def can_be_cancelled(self) -> bool:
        """Check if order can be cancelled (voided)."""
        return self.status in [OrderStatus.AUTHORIZED, OrderStatus.PENDING]
    
    def can_be_refunded(self) -> bool:
        """Check if order can be refunded."""
        return self.status in [
            OrderStatus.COMPLETED,
            OrderStatus.PARTIALLY_REFUNDED
        ] and self.remaining_amount > 0

