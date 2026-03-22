"""
Transaction model for logging all payment operations.
"""
import uuid
import enum
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, String, DateTime, Numeric, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.session import Base


class TransactionType(str, enum.Enum):
    """Enum for transaction types."""
    AUTHORIZE = "authorize"
    CAPTURE = "capture"
    PURCHASE = "purchase"  # Auth + Capture in one step
    VOID = "void"
    REFUND = "refund"


class TransactionStatus(str, enum.Enum):
    """Enum for transaction status."""
    SUCCESS = "success"
    FAILURE = "failure"
    PENDING = "pending"
    DECLINED = "declined"
    ERROR = "error"


class Transaction(Base):
    """Transaction model for logging all payment operations."""
    
    __tablename__ = "transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    
    # Authorize.Net transaction details
    authorize_net_transaction_id = Column(String(50), nullable=True, index=True)
    
    # Transaction details
    transaction_type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    
    # Status and response
    status = Column(
        Enum(TransactionStatus),
        default=TransactionStatus.PENDING,
        nullable=False
    )
    response_code = Column(String(10), nullable=True)
    response_message = Column(Text, nullable=True)
    auth_code = Column(String(20), nullable=True)
    avs_result_code = Column(String(10), nullable=True)
    cvv_result_code = Column(String(10), nullable=True)
    
    # Error details (if any)
    error_code = Column(String(20), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Raw response for debugging
    raw_response = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    order = relationship("Order", back_populates="transactions")
    
    def __repr__(self):
        return (
            f"<Transaction(id={self.id}, type={self.transaction_type}, "
            f"amount={self.amount}, status={self.status})>"
        )
    
    @property
    def is_successful(self) -> bool:
        """Check if transaction was successful."""
        return self.status == TransactionStatus.SUCCESS

