"""
Unit tests for transaction and order endpoints.
"""
import pytest
from httpx import AsyncClient


class TestTransactionEndpoints:
    """Test cases for transaction endpoints."""
    
    @pytest.mark.asyncio
    async def test_list_transactions(
        self, client: AsyncClient, auth_headers, test_transaction
    ):
        """Test listing transactions."""
        response = await client.get(
            "/api/v1/transactions",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "transactions" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "total_pages" in data
    
    @pytest.mark.asyncio
    async def test_list_transactions_with_pagination(
        self, client: AsyncClient, auth_headers, test_transaction
    ):
        """Test transaction pagination."""
        response = await client.get(
            "/api/v1/transactions?page=1&page_size=5",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 5
    
    @pytest.mark.asyncio
    async def test_get_transaction_detail(
        self, client: AsyncClient, auth_headers, test_transaction
    ):
        """Test getting transaction details."""
        response = await client.get(
            f"/api/v1/transactions/{test_transaction.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_transaction.id)
        assert data["transaction_type"] == "purchase"
    
    @pytest.mark.asyncio
    async def test_get_transaction_not_found(
        self, client: AsyncClient, auth_headers
    ):
        """Test getting non-existent transaction."""
        from uuid import uuid4
        
        response = await client.get(
            f"/api/v1/transactions/{uuid4()}",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_list_transactions_unauthenticated(
        self, client: AsyncClient
    ):
        """Test listing transactions without authentication."""
        response = await client.get("/api/v1/transactions")
        
        assert response.status_code == 403


class TestOrderEndpoints:
    """Test cases for order endpoints."""
    
    @pytest.mark.asyncio
    async def test_list_orders(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test listing orders."""
        response = await client.get(
            "/api/v1/orders",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "orders" in data
        assert "total" in data
    
    @pytest.mark.asyncio
    async def test_get_order_detail(
        self, client: AsyncClient, auth_headers, test_order
    ):
        """Test getting order details."""
        response = await client.get(
            f"/api/v1/orders/{test_order.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_order.id)
        assert data["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_get_order_not_found(
        self, client: AsyncClient, auth_headers
    ):
        """Test getting non-existent order."""
        from uuid import uuid4
        
        response = await client.get(
            f"/api/v1/orders/{uuid4()}",
            headers=auth_headers
        )
        
        assert response.status_code == 404

