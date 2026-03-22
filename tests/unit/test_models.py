"""
Unit tests for models.
"""
import pytest
from decimal import Decimal
from uuid import uuid4

from app.models.order import Order, OrderStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus


class TestOrderModel:
    """Test cases for Order model."""
    
    def test_order_creation(self):
        """Test order model creation."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            currency="USD",
            status=OrderStatus.PENDING
        )
        
        assert order.amount == Decimal("100.00")
        assert order.currency == "USD"
        assert order.status == OrderStatus.PENDING
    
    def test_order_remaining_amount(self):
        """Test remaining amount calculation."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            currency="USD",
            refunded_amount=Decimal("30.00")
        )
        
        assert order.remaining_amount == Decimal("70.00")
    
    def test_order_remaining_amount_no_refund(self):
        """Test remaining amount with no refunds."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            currency="USD",
            refunded_amount=Decimal("0.00")
        )
        
        assert order.remaining_amount == Decimal("100.00")
    
    def test_order_can_be_captured_authorized(self):
        """Test can_be_captured for authorized order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.AUTHORIZED
        )
        
        assert order.can_be_captured() is True
    
    def test_order_can_be_captured_completed(self):
        """Test can_be_captured for completed order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.COMPLETED
        )
        
        assert order.can_be_captured() is False
    
    def test_order_can_be_cancelled_authorized(self):
        """Test can_be_cancelled for authorized order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.AUTHORIZED
        )
        
        assert order.can_be_cancelled() is True
    
    def test_order_can_be_cancelled_completed(self):
        """Test can_be_cancelled for completed order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.COMPLETED
        )
        
        assert order.can_be_cancelled() is False
    
    def test_order_can_be_refunded_completed(self):
        """Test can_be_refunded for completed order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.COMPLETED,
            refunded_amount=Decimal("0.00")
        )
        
        assert order.can_be_refunded() is True
    
    def test_order_can_be_refunded_fully_refunded(self):
        """Test can_be_refunded for fully refunded order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.REFUNDED,
            refunded_amount=Decimal("100.00")
        )
        
        assert order.can_be_refunded() is False
    
    def test_order_can_be_refunded_partially_refunded(self):
        """Test can_be_refunded for partially refunded order."""
        order = Order(
            user_id=uuid4(),
            amount=Decimal("100.00"),
            status=OrderStatus.PARTIALLY_REFUNDED,
            refunded_amount=Decimal("50.00")
        )
        
        assert order.can_be_refunded() is True


class TestTransactionModel:
    """Test cases for Transaction model."""
    
    def test_transaction_creation(self):
        """Test transaction model creation."""
        transaction = Transaction(
            order_id=uuid4(),
            transaction_type=TransactionType.PURCHASE,
            amount=Decimal("100.00"),
            status=TransactionStatus.SUCCESS
        )
        
        assert transaction.transaction_type == TransactionType.PURCHASE
        assert transaction.amount == Decimal("100.00")
        assert transaction.status == TransactionStatus.SUCCESS
    
    def test_transaction_is_successful_true(self):
        """Test is_successful property for successful transaction."""
        transaction = Transaction(
            order_id=uuid4(),
            transaction_type=TransactionType.PURCHASE,
            amount=Decimal("100.00"),
            status=TransactionStatus.SUCCESS
        )
        
        assert transaction.is_successful is True
    
    def test_transaction_is_successful_false(self):
        """Test is_successful property for failed transaction."""
        transaction = Transaction(
            order_id=uuid4(),
            transaction_type=TransactionType.PURCHASE,
            amount=Decimal("100.00"),
            status=TransactionStatus.FAILURE
        )
        
        assert transaction.is_successful is False


class TestOrderStatus:
    """Test cases for OrderStatus enum."""
    
    def test_order_status_values(self):
        """Test all order status values exist."""
        assert OrderStatus.PENDING.value == "pending"
        assert OrderStatus.AUTHORIZED.value == "authorized"
        assert OrderStatus.COMPLETED.value == "completed"
        assert OrderStatus.CANCELLED.value == "cancelled"
        assert OrderStatus.REFUNDED.value == "refunded"
        assert OrderStatus.PARTIALLY_REFUNDED.value == "partially_refunded"
        assert OrderStatus.FAILED.value == "failed"


class TestTransactionType:
    """Test cases for TransactionType enum."""
    
    def test_transaction_type_values(self):
        """Test all transaction type values exist."""
        assert TransactionType.AUTHORIZE.value == "authorize"
        assert TransactionType.CAPTURE.value == "capture"
        assert TransactionType.PURCHASE.value == "purchase"
        assert TransactionType.VOID.value == "void"
        assert TransactionType.REFUND.value == "refund"


class TestTransactionStatus:
    """Test cases for TransactionStatus enum."""
    
    def test_transaction_status_values(self):
        """Test all transaction status values exist."""
        assert TransactionStatus.SUCCESS.value == "success"
        assert TransactionStatus.FAILURE.value == "failure"
        assert TransactionStatus.PENDING.value == "pending"
        assert TransactionStatus.DECLINED.value == "declined"
        assert TransactionStatus.ERROR.value == "error"

