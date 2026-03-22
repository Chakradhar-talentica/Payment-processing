"""
Unit tests for Authorize.Net service layer.
"""
import pytest
from unittest.mock import patch, MagicMock
from decimal import Decimal

from app.services.authorize_net.client import AuthorizeNetClient
from app.schemas.payment import CardInfo, BillingAddress


class TestAuthorizeNetClient:
    """Test cases for Authorize.Net client."""
    
    def test_client_initialization(self):
        """Test client initializes with settings."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test_login"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test_key"
            mock_settings.AUTHORIZE_NET_SANDBOX = True
            
            client = AuthorizeNetClient()
            
            assert client.api_login_id == "test_login"
            assert client.transaction_key == "test_key"
            assert client.is_sandbox is True
    
    def test_get_merchant_auth(self):
        """Test merchant authentication object creation."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test_login"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test_key"
            mock_settings.AUTHORIZE_NET_SANDBOX = True
            
            client = AuthorizeNetClient()
            merchant_auth = client.get_merchant_auth()
            
            assert merchant_auth.name == "test_login"
            assert merchant_auth.transactionKey == "test_key"
    
    def test_create_payment_type(self):
        """Test payment type creation."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test"
            mock_settings.AUTHORIZE_NET_SANDBOX = True
            
            client = AuthorizeNetClient()
            payment = client.create_payment_type(
                card_number="4111111111111111",
                expiration_date="1225",
                cvv="123"
            )
            
            assert payment.creditCard.cardNumber == "4111111111111111"
            assert payment.creditCard.expirationDate == "1225"
            assert payment.creditCard.cardCode == "123"
    
    def test_create_billing_address(self):
        """Test billing address creation."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test"
            mock_settings.AUTHORIZE_NET_SANDBOX = True
            
            client = AuthorizeNetClient()
            billing = client.create_billing_address(
                first_name="John",
                last_name="Doe",
                address="123 Main St",
                city="Anytown",
                state="CA",
                zip_code="12345",
                country="US"
            )
            
            assert billing.firstName == "John"
            assert billing.lastName == "Doe"
            assert billing.address == "123 Main St"
    
    def test_create_order_info(self):
        """Test order info creation."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test"
            mock_settings.AUTHORIZE_NET_SANDBOX = True
            
            client = AuthorizeNetClient()
            order = client.create_order_info(
                order_id="12345",
                description="Test order"
            )
            
            assert order.invoiceNumber == "12345"
            assert order.description == "Test order"

    def test_parse_response_success(self):
        """Test successful response parsing."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test"
            mock_settings.AUTHORIZE_NET_SANDBOX = True

            client = AuthorizeNetClient()

            # Create mock response
            mock_response = MagicMock()
            mock_response.messages.resultCode = "Ok"
            mock_response.transactionResponse.responseCode = "1"
            mock_response.transactionResponse.transId = "12345678"
            mock_response.transactionResponse.authCode = "ABC123"
            mock_response.transactionResponse.avsResultCode = "Y"
            mock_response.transactionResponse.cvvResultCode = "M"
            mock_response.transactionResponse.messages.message = [MagicMock(description="Approved")]

            success, result = client._parse_response(mock_response)

            assert success is True
            assert result["transaction_id"] == "12345678"
            assert result["response_code"] == "1"

    def test_parse_response_none(self):
        """Test None response handling."""
        with patch('app.services.authorize_net.client.settings') as mock_settings:
            mock_settings.AUTHORIZE_NET_API_LOGIN_ID = "test"
            mock_settings.AUTHORIZE_NET_TRANSACTION_KEY = "test"
            mock_settings.AUTHORIZE_NET_SANDBOX = True

            client = AuthorizeNetClient()
            success, result = client._parse_response(None)

            assert success is False
            assert "No response" in result["error_message"]
