"""
Unit tests for refund endpoints.
"""
import pytest
from unittest.mock import patch
from httpx import AsyncClient
from decimal import Decimal


class TestRefundEndpoints:
    """Test cases for refund endpoints."""
    
    @pytest.mark.asyncio
    async def test_refund_success(
        self, client: AsyncClient, auth_headers,
        test_order, mock_authorize_net_success
    ):
        """Test successful refund."""
        with patch('app.api.v1.endpoints.refunds.process_refund') as mock_refund:
            mock_refund.return_value = mock_authorize_net_success
            
            response = await client.post(
                f"/api/v1/refunds/{test_order.id}",
                headers=auth_headers,
                json={
                    "last_four": "1111",
                    "reason": "Customer request"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["order"]["status"] == "refunded"
    
    @pytest.mark.asyncio
    async def test_partial_refund_success(
        self, client: AsyncClient, auth_headers,
        test_order, mock_authorize_net_success
    ):
        """Test successful partial refund."""
        with patch('app.api.v1.endpoints.refunds.process_refund') as mock_refund:
            mock_refund.return_value = mock_authorize_net_success
            
            response = await client.post(
                f"/api/v1/refunds/{test_order.id}/partial",
                headers=auth_headers,
                json={
                    "amount": 25.00,
                    "last_four": "1111",
                    "reason": "Partial refund"
                }
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["order"]["status"] == "partially_refunded"
    
    @pytest.mark.asyncio
    async def test_refund_exceeds_amount(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test refund amount exceeding order amount."""
        response = await client.post(
            f"/api/v1/refunds/{test_order.id}",
            headers=auth_headers,
            json={
                "amount": 200.00,  # Exceeds order amount
                "last_four": "1111"
            }
        )
        
        assert response.status_code == 400
        assert "exceeds" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_refund_order_not_found(
        self, client: AsyncClient, auth_headers
    ):
        """Test refund with non-existent order."""
        from uuid import uuid4
        
        response = await client.post(
            f"/api/v1/refunds/{uuid4()}",
            headers=auth_headers,
            json={
                "last_four": "1111"
            }
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_refund_invalid_state(
        self, client: AsyncClient, auth_headers, authorized_order
    ):
        """Test refund on authorized (not completed) order."""
        response = await client.post(
            f"/api/v1/refunds/{authorized_order.id}",
            headers=auth_headers,
            json={
                "last_four": "1111"
            }
        )
        
        assert response.status_code == 400
        assert "cannot be refunded" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_partial_refund_missing_amount(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test partial refund without amount."""
        response = await client.post(
            f"/api/v1/refunds/{test_order.id}/partial",
            headers=auth_headers,
            json={
                "last_four": "1111"
            }
        )
        
        assert response.status_code == 400
        assert "Amount is required" in response.json()["detail"]

