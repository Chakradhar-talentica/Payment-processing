# Project Structure

This document explains the structure of the Payment Processing System and the purpose of each folder and key module.

```
payment-processing-system/
│
├── app/                            # Main application package
│   ├── __init__.py
│   ├── main.py                     # FastAPI application entry point
│   │
│   ├── api/                        # API layer
│   │   ├── __init__.py
│   │   ├── deps.py                 # Dependency injection (DB sessions, auth)
│   │   │
│   │   └── v1/                     # API version 1
│   │       ├── __init__.py
│   │       ├── router.py           # API router configuration
│   │       │
│   │       └── endpoints/          # API endpoints
│   │           ├── __init__.py
│   │           ├── auth.py         # Authentication endpoints (register, login)
│   │           ├── payments.py     # Payment endpoints (purchase, auth, capture, cancel)
│   │           ├── refunds.py      # Refund endpoints (full, partial)
│   │           └── transactions.py # Transaction/Order query endpoints
│   │
│   ├── core/                       # Core configuration and utilities
│   │   ├── __init__.py
│   │   ├── config.py               # Application settings (env vars)
│   │   ├── security.py             # JWT and password utilities
│   │   └── exceptions.py           # Custom exception handlers
│   │
│   ├── db/                         # Database layer
│   │   ├── __init__.py
│   │   ├── session.py              # Database session management
│   │   │
│   │   └── migrations/             # Alembic migrations
│   │       ├── env.py              # Alembic environment config
│   │       ├── script.py.mako      # Migration script template
│   │       │
│   │       └── versions/           # Migration version files
│   │           └── 001_initial.py  # Initial database schema
│   │
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py                 # User model
│   │   ├── order.py                # Order model with status tracking
│   │   └── transaction.py          # Transaction model for payment operations
│   │
│   ├── schemas/                    # Pydantic schemas (request/response)
│   │   ├── __init__.py
│   │   ├── user.py                 # User-related schemas
│   │   └── payment.py              # Payment-related schemas
│   │
│   └── services/                   # Business logic services
│       ├── __init__.py
│       │
│       └── authorize_net/          # Authorize.Net integration
│           ├── __init__.py
│           ├── client.py           # SDK client wrapper
│           ├── purchase.py         # Purchase transactions
│           ├── authorize.py        # Auth-only transactions
│           ├── capture.py          # Capture transactions
│           ├── void.py             # Void/cancel transactions
│           └── refund.py           # Refund transactions
│
├── tests/                          # Test suite
│   ├── __init__.py
│   ├── conftest.py                 # Pytest fixtures and configuration
│   │
│   ├── unit/                       # Unit tests
│   │   ├── __init__.py
│   │   ├── test_auth.py            # Authentication tests
│   │   ├── test_payments.py        # Payment endpoint tests
│   │   ├── test_refunds.py         # Refund endpoint tests
│   │   ├── test_transactions.py    # Transaction endpoint tests
│   │   ├── test_security.py        # Security utility tests
│   │   ├── test_authorize_net.py   # Authorize.Net service tests
│   │   ├── test_models.py          # Model tests
│   │   └── test_schemas.py         # Schema validation tests
│   │
│   ├── integration/                # Integration tests
│   │   └── __init__.py
│   │
│   └── mocks/                      # Mock objects for testing
│       ├── __init__.py
│       └── authorize_net_mocks.py  # Authorize.Net mock responses
│
├── docs/                           # Documentation
│   ├── Architecture.md             # System architecture
│   ├── PROJECT_STRUCTURE.md        # This file
│   ├── API-SPECIFICATION.yml       # OpenAPI specification
│   ├── TESTING_STRATEGY.md         # Testing strategy
│   └── TEST_REPORT.md              # Test coverage report
│
├── screenshots/                    # Screenshots for documentation
│   └── (database views, transaction screenshots)
│
├── .env.example                    # Environment variable template
├── .gitignore                      # Git ignore patterns
├── alembic.ini                     # Alembic configuration
├── docker-compose.yml              # Docker Compose configuration
├── Dockerfile                      # Docker image configuration
├── pytest.ini                      # Pytest configuration
├── requirements.txt                # Python dependencies
├── README.md                       # Project overview
├── CHAT_HISTORY.md                 # AI assistant conversation log
└── PROJECT_STRUCTURE.md            # Project structure (this file)
```

## Key Modules Explained

### `app/main.py`
The FastAPI application entry point. Configures:
- CORS middleware
- Exception handlers
- API router registration
- Lifespan events (startup/shutdown)

### `app/api/deps.py`
Dependency injection functions:
- `get_db()`: Provides async database sessions
- `get_current_user()`: JWT authentication dependency
- `get_current_user_optional()`: Optional authentication

### `app/core/config.py`
Application settings using Pydantic Settings:
- Loads from environment variables
- Provides typed configuration
- Cached for performance

### `app/core/security.py`
Security utilities:
- Password hashing (bcrypt)
- JWT token creation/validation
- Token data models

### `app/services/authorize_net/client.py`
Authorize.Net SDK wrapper:
- Handles API authentication
- Creates payment objects
- Executes and parses transactions

### `app/models/`
SQLAlchemy ORM models:
- **User**: API authentication
- **Order**: Business order tracking with status
- **Transaction**: Payment operation audit log

### `app/schemas/`
Pydantic schemas for:
- Request validation
- Response serialization
- Data transformation

## Design Patterns

### Repository Pattern
Database operations are abstracted through SQLAlchemy models and async sessions.

### Service Layer
Business logic is encapsulated in service modules (e.g., `services/authorize_net/`).

### Dependency Injection
FastAPI's dependency system provides:
- Database sessions
- Authentication
- Configuration

### Factory Pattern
The Authorize.Net client creates payment objects through factory methods.

## API Versioning

APIs are versioned under `/api/v1/`. This allows for:
- Backward compatibility
- Independent evolution of API versions
- Clear upgrade paths for clients

