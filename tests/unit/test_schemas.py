"""
Unit tests for Pydantic schemas.
"""
import pytest
from decimal import Decimal
from pydantic import ValidationError

from app.schemas.payment import (
    CardInfo,
    BillingAddress,
    PurchaseRequest,
    AuthorizeRequest,
    RefundRequest
)
from app.schemas.user import UserCreate, UserLogin


class TestCardInfoSchema:
    """Test cases for CardInfo schema."""
    
    def test_valid_card_info(self):
        """Test valid card info creation."""
        card = CardInfo(
            card_number="4111111111111111",
            expiration_date="1225",
            cvv="123"
        )
        
        assert card.card_number == "4111111111111111"
        assert card.expiration_date == "1225"
        assert card.cvv == "123"
    
    def test_card_number_with_spaces(self):
        """Test card number with spaces gets cleaned."""
        card = CardInfo(
            card_number="4111 1111 1111 1111",
            expiration_date="1225",
            cvv="123"
        )
        
        assert card.card_number == "4111111111111111"
    
    def test_card_number_with_dashes(self):
        """Test card number with dashes gets cleaned."""
        card = CardInfo(
            card_number="4111-1111-1111-1111",
            expiration_date="1225",
            cvv="123"
        )
        
        assert card.card_number == "4111111111111111"
    
    def test_invalid_card_number_letters(self):
        """Test card number with letters fails validation."""
        with pytest.raises(ValidationError):
            CardInfo(
                card_number="4111abcd11111111",
                expiration_date="1225",
                cvv="123"
            )
    
    def test_invalid_expiration_month(self):
        """Test invalid expiration month fails validation."""
        with pytest.raises(ValidationError):
            CardInfo(
                card_number="4111111111111111",
                expiration_date="1325",  # Month 13 is invalid
                cvv="123"
            )
    
    def test_invalid_expiration_format(self):
        """Test invalid expiration format fails validation."""
        with pytest.raises(ValidationError):
            CardInfo(
                card_number="4111111111111111",
                expiration_date="12/25",  # Wrong format
                cvv="123"
            )
    
    def test_cvv_too_short(self):
        """Test CVV that's too short fails validation."""
        with pytest.raises(ValidationError):
            CardInfo(
                card_number="4111111111111111",
                expiration_date="1225",
                cvv="12"  # Too short
            )


class TestBillingAddressSchema:
    """Test cases for BillingAddress schema."""
    
    def test_valid_billing_address(self):
        """Test valid billing address creation."""
        billing = BillingAddress(
            first_name="John",
            last_name="Doe",
            address="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="12345",
            country="US"
        )
        
        assert billing.first_name == "John"
        assert billing.last_name == "Doe"
    
    def test_billing_address_minimal(self):
        """Test minimal billing address (only required fields)."""
        billing = BillingAddress(
            first_name="John",
            last_name="Doe"
        )
        
        assert billing.first_name == "John"
        assert billing.address is None


class TestPurchaseRequestSchema:
    """Test cases for PurchaseRequest schema."""
    
    def test_valid_purchase_request(self):
        """Test valid purchase request creation."""
        request = PurchaseRequest(
            amount=Decimal("100.00"),
            card=CardInfo(
                card_number="4111111111111111",
                expiration_date="1225",
                cvv="123"
            ),
            description="Test purchase"
        )
        
        assert request.amount == Decimal("100.00")
        assert request.currency == "USD"
    
    def test_purchase_request_zero_amount(self):
        """Test purchase request with zero amount fails."""
        with pytest.raises(ValidationError):
            PurchaseRequest(
                amount=Decimal("0.00"),
                card=CardInfo(
                    card_number="4111111111111111",
                    expiration_date="1225",
                    cvv="123"
                )
            )
    
    def test_purchase_request_negative_amount(self):
        """Test purchase request with negative amount fails."""
        with pytest.raises(ValidationError):
            PurchaseRequest(
                amount=Decimal("-10.00"),
                card=CardInfo(
                    card_number="4111111111111111",
                    expiration_date="1225",
                    cvv="123"
                )
            )


class TestRefundRequestSchema:
    """Test cases for RefundRequest schema."""
    
    def test_valid_refund_request(self):
        """Test valid refund request creation."""
        request = RefundRequest(
            amount=Decimal("50.00"),
            last_four="1111",
            reason="Customer request"
        )
        
        assert request.amount == Decimal("50.00")
        assert request.last_four == "1111"
    
    def test_refund_request_no_amount(self):
        """Test refund request without amount (full refund)."""
        request = RefundRequest(
            last_four="1111"
        )
        
        assert request.amount is None
    
    def test_refund_request_invalid_last_four(self):
        """Test refund request with invalid last four fails."""
        with pytest.raises(ValidationError):
            RefundRequest(
                last_four="12",  # Too short
                amount=Decimal("50.00")
            )


class TestUserSchemas:
    """Test cases for user schemas."""
    
    def test_valid_user_create(self):
        """Test valid user creation schema."""
        user = UserCreate(
            email="test@example.com",
            password="securepassword123",
            full_name="Test User"
        )
        
        assert user.email == "test@example.com"
    
    def test_user_create_invalid_email(self):
        """Test user creation with invalid email fails."""
        with pytest.raises(ValidationError):
            UserCreate(
                email="invalid-email",
                password="securepassword123"
            )
    
    def test_user_create_short_password(self):
        """Test user creation with short password fails."""
        with pytest.raises(ValidationError):
            UserCreate(
                email="test@example.com",
                password="short"  # Less than 8 characters
            )
    
    def test_valid_user_login(self):
        """Test valid user login schema."""
        login = UserLogin(
            email="test@example.com",
            password="securepassword123"
        )
        
        assert login.email == "test@example.com"

