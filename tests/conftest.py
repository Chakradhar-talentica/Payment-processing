"""
Pytest configuration and fixtures.
"""
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from unittest.mock import MagicMock, patch
from uuid import uuid4
from decimal import Decimal

from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import Base, get_async_session
from app.core.security import create_access_token, get_password_hash
from app.models import User, Order, Transaction, OrderStatus, TransactionType, TransactionStatus


# Test database URLs (using SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
TEST_DATABASE_URL_SYNC = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def async_engine():
    """Create async engine for tests."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture(scope="function")
async def async_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create async session for tests."""
    async_session_maker = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False
    )
    
    async with async_session_maker() as session:
        yield session


@pytest.fixture(scope="function")
async def client(async_session) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with overridden dependencies."""
    
    async def override_get_async_session():
        yield async_session
    
    app.dependency_overrides[get_async_session] = override_get_async_session
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(async_session) -> User:
    """Create a test user."""
    user = User(
        id=uuid4(),
        email="test@example.com",
        hashed_password=get_password_hash("testpassword123"),
        full_name="Test User",
        is_active=True
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)
    return user


@pytest.fixture
def auth_token(test_user) -> str:
    """Create authentication token for test user."""
    return create_access_token(
        data={"sub": str(test_user.id), "email": test_user.email}
    )


@pytest.fixture
def auth_headers(auth_token) -> dict:
    """Create authentication headers."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
async def test_order(async_session, test_user) -> Order:
    """Create a test order."""
    order = Order(
        id=uuid4(),
        user_id=test_user.id,
        amount=Decimal("100.00"),
        currency="USD",
        description="Test Order",
        status=OrderStatus.COMPLETED,
        authorize_net_transaction_id="12345678"
    )
    async_session.add(order)
    await async_session.commit()
    await async_session.refresh(order)
    return order


@pytest.fixture
async def authorized_order(async_session, test_user) -> Order:
    """Create a test order in authorized state."""
    order = Order(
        id=uuid4(),
        user_id=test_user.id,
        amount=Decimal("100.00"),
        currency="USD",
        description="Authorized Order",
        status=OrderStatus.AUTHORIZED,
        authorize_net_transaction_id="87654321"
    )
    async_session.add(order)
    await async_session.commit()
    await async_session.refresh(order)
    return order


@pytest.fixture
async def test_transaction(async_session, test_order) -> Transaction:
    """Create a test transaction."""
    transaction = Transaction(
        id=uuid4(),
        order_id=test_order.id,
        authorize_net_transaction_id="12345678",
        transaction_type=TransactionType.PURCHASE,
        amount=Decimal("100.00"),
        status=TransactionStatus.SUCCESS,
        response_code="1",
        response_message="This transaction has been approved.",
        auth_code="ABC123"
    )
    async_session.add(transaction)
    await async_session.commit()
    await async_session.refresh(transaction)
    return transaction


@pytest.fixture
def mock_authorize_net_success():
    """Mock successful Authorize.Net response."""
    return (True, {
        "success": True,
        "transaction_id": "12345678",
        "response_code": "1",
        "response_message": "This transaction has been approved.",
        "auth_code": "ABC123",
        "avs_result_code": "Y",
        "cvv_result_code": "M",
        "error_code": None,
        "error_message": None,
        "raw_response": None
    })


@pytest.fixture
def mock_authorize_net_failure():
    """Mock failed Authorize.Net response."""
    return (False, {
        "success": False,
        "transaction_id": None,
        "response_code": "2",
        "response_message": None,
        "auth_code": None,
        "avs_result_code": None,
        "cvv_result_code": None,
        "error_code": "6",
        "error_message": "The credit card number is invalid.",
        "raw_response": None
    })


@pytest.fixture
def valid_card_data():
    """Valid test card data for Authorize.Net sandbox."""
    return {
        "card_number": "4111111111111111",
        "expiration_date": "1225",
        "cvv": "123"
    }


@pytest.fixture
def valid_billing_data():
    """Valid billing address data."""
    return {
        "first_name": "John",
        "last_name": "Doe",
        "address": "123 Main St",
        "city": "Anytown",
        "state": "CA",
        "zip_code": "12345",
        "country": "US"
    }

