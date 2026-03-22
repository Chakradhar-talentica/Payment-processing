"""
Unit tests for payment endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock
from httpx import AsyncClient
from decimal import Decimal


class TestPurchaseEndpoint:
    """Test cases for purchase endpoint."""
    
    @pytest.mark.asyncio
    async def test_purchase_success(
        self, client: AsyncClient, auth_headers, 
        valid_card_data, valid_billing_data, mock_authorize_net_success
    ):
        """Test successful purchase transaction."""
        with patch('app.api.v1.endpoints.payments.process_purchase') as mock_purchase:
            mock_purchase.return_value = mock_authorize_net_success
            
            response = await client.post(
                "/api/v1/payments/purchase",
                headers=auth_headers,
                json={
                    "amount": 50.00,
                    "card": valid_card_data,
                    "billing": valid_billing_data,
                    "description": "Test purchase",
                    "currency": "USD"
                }
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["success"] is True
            assert "order" in data
            assert "transaction" in data
            assert data["order"]["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_purchase_failure(
        self, client: AsyncClient, auth_headers,
        valid_card_data, mock_authorize_net_failure
    ):
        """Test failed purchase transaction."""
        with patch('app.api.v1.endpoints.payments.process_purchase') as mock_purchase:
            mock_purchase.return_value = mock_authorize_net_failure
            
            response = await client.post(
                "/api/v1/payments/purchase",
                headers=auth_headers,
                json={
                    "amount": 50.00,
                    "card": valid_card_data,
                    "description": "Test purchase"
                }
            )
            
            assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_purchase_unauthenticated(
        self, client: AsyncClient, valid_card_data
    ):
        """Test purchase without authentication."""
        response = await client.post(
            "/api/v1/payments/purchase",
            json={
                "amount": 50.00,
                "card": valid_card_data
            }
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_purchase_invalid_amount(
        self, client: AsyncClient, auth_headers, valid_card_data
    ):
        """Test purchase with invalid amount."""
        response = await client.post(
            "/api/v1/payments/purchase",
            headers=auth_headers,
            json={
                "amount": -10.00,
                "card": valid_card_data
            }
        )
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_purchase_invalid_card(self, client: AsyncClient, auth_headers):
        """Test purchase with invalid card data."""
        response = await client.post(
            "/api/v1/payments/purchase",
            headers=auth_headers,
            json={
                "amount": 50.00,
                "card": {
                    "card_number": "123",  # Invalid
                    "expiration_date": "1225",
                    "cvv": "123"
                }
            }
        )
        
        assert response.status_code == 422


class TestAuthorizeEndpoint:
    """Test cases for authorize endpoint."""
    
    @pytest.mark.asyncio
    async def test_authorize_success(
        self, client: AsyncClient, auth_headers,
        valid_card_data, mock_authorize_net_success
    ):
        """Test successful authorization."""
        with patch('app.api.v1.endpoints.payments.process_authorize') as mock_auth:
            mock_auth.return_value = mock_authorize_net_success
            
            response = await client.post(
                "/api/v1/payments/authorize",
                headers=auth_headers,
                json={
                    "amount": 100.00,
                    "card": valid_card_data,
                    "description": "Test authorization"
                }
            )
            
            assert response.status_code == 201
            data = response.json()
            assert data["success"] is True
            assert data["order"]["status"] == "authorized"
    
    @pytest.mark.asyncio
    async def test_authorize_failure(
        self, client: AsyncClient, auth_headers,
        valid_card_data, mock_authorize_net_failure
    ):
        """Test failed authorization."""
        with patch('app.api.v1.endpoints.payments.process_authorize') as mock_auth:
            mock_auth.return_value = mock_authorize_net_failure
            
            response = await client.post(
                "/api/v1/payments/authorize",
                headers=auth_headers,
                json={
                    "amount": 100.00,
                    "card": valid_card_data
                }
            )
            
            assert response.status_code == 400


class TestCaptureEndpoint:
    """Test cases for capture endpoint."""
    
    @pytest.mark.asyncio
    async def test_capture_success(
        self, client: AsyncClient, auth_headers,
        authorized_order, mock_authorize_net_success
    ):
        """Test successful capture."""
        with patch('app.api.v1.endpoints.payments.process_capture') as mock_capture:
            mock_capture.return_value = mock_authorize_net_success
            
            response = await client.post(
                f"/api/v1/payments/{authorized_order.id}/capture",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["order"]["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_capture_order_not_found(
        self, client: AsyncClient, auth_headers
    ):
        """Test capture with non-existent order."""
        from uuid import uuid4
        
        response = await client.post(
            f"/api/v1/payments/{uuid4()}/capture",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_capture_invalid_state(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test capture on completed order (invalid state)."""
        response = await client.post(
            f"/api/v1/payments/{test_order.id}/capture",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "cannot be captured" in response.json()["detail"]


class TestCancelEndpoint:
    """Test cases for cancel endpoint."""
    
    @pytest.mark.asyncio
    async def test_cancel_success(
        self, client: AsyncClient, auth_headers,
        authorized_order, mock_authorize_net_success
    ):
        """Test successful cancellation."""
        with patch('app.api.v1.endpoints.payments.process_void') as mock_void:
            mock_void.return_value = mock_authorize_net_success
            
            response = await client.post(
                f"/api/v1/payments/{authorized_order.id}/cancel",
                headers=auth_headers,
                json={"reason": "Customer requested cancellation"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["order"]["status"] == "cancelled"
    
    @pytest.mark.asyncio
    async def test_cancel_completed_order(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test cancellation of completed order (should fail)."""
        response = await client.post(
            f"/api/v1/payments/{test_order.id}/cancel",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "cannot be cancelled" in response.json()["detail"]

