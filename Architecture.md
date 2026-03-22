# Architecture Documentation

## System Overview

The Payment Processing System is a RESTful API service built with FastAPI that integrates with Authorize.Net Sandbox for payment processing. The system follows a layered architecture pattern with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│              (Web Apps, Mobile Apps, Third-party Services)       │
└─────────────────────────────────┬───────────────────────────────┘
                                  │ HTTPS
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer (FastAPI)                      │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │   Auth API   │ │ Payments API │ │  Refunds API │            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
│  ┌──────────────┐ ┌──────────────┐                              │
│  │ Orders API   │ │Transactions  │                              │
│  │              │ │    API       │                              │
│  └──────────────┘ └──────────────┘                              │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              JWT Authentication Middleware                │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Service Layer                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                 Authorize.Net Service                     │   │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │   │
│  │  │Purchase │ │Authorize│ │ Capture │ │  Void   │        │   │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘        │   │
│  │  ┌─────────┐                                             │   │
│  │  │ Refund  │                                             │   │
│  │  └─────────┘                                             │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────────┘
                          │
          ┌───────────────┴───────────────┐
          │                               │
          ▼                               ▼
┌─────────────────────┐         ┌─────────────────────┐
│   Data Layer        │         │   External Service  │
│   (PostgreSQL)      │         │   (Authorize.Net)   │
│                     │         │                     │
│   ┌──────────────┐  │         │   ┌──────────────┐  │
│   │    Users     │  │         │   │   Sandbox    │  │
│   └──────────────┘  │         │   │     API      │  │
│   ┌──────────────┐  │         │   └──────────────┘  │
│   │    Orders    │  │         │                     │
│   └──────────────┘  │         └─────────────────────┘
│   ┌──────────────┐  │
│   │ Transactions │  │
│   └──────────────┘  │
│                     │
└─────────────────────┘
```

## Payment Flows

### 1. Purchase Flow (Auth + Capture)

```
Client                 API                  Service              Authorize.Net
  │                     │                      │                       │
  │  POST /purchase     │                      │                       │
  │────────────────────►│                      │                       │
  │                     │  Create Order        │                       │
  │                     │─────────────────────►│                       │
  │                     │                      │  authCaptureTransaction│
  │                     │                      │──────────────────────►│
  │                     │                      │                       │
  │                     │                      │◄──────────────────────│
  │                     │                      │  Transaction Response │
  │                     │◄─────────────────────│                       │
  │                     │  Save Transaction    │                       │
  │◄────────────────────│                      │                       │
  │  Order + Transaction│                      │                       │
```

### 2. Authorize + Capture Flow (Two-Step)

```
Client                 API                  Service              Authorize.Net
  │                     │                      │                       │
  │  POST /authorize    │                      │                       │
  │────────────────────►│                      │                       │
  │                     │  Create Order        │                       │
  │                     │  (status: pending)   │                       │
  │                     │─────────────────────►│  authOnlyTransaction  │
  │                     │                      │──────────────────────►│
  │                     │                      │◄──────────────────────│
  │◄────────────────────│                      │                       │
  │  Order (authorized) │                      │                       │
  │                     │                      │                       │
  │  [Later...]         │                      │                       │
  │                     │                      │                       │
  │  POST /capture      │                      │                       │
  │────────────────────►│                      │                       │
  │                     │  Get Order           │                       │
  │                     │─────────────────────►│ priorAuthCaptureTransaction
  │                     │                      │──────────────────────►│
  │                     │                      │◄──────────────────────│
  │◄────────────────────│                      │                       │
  │  Order (completed)  │                      │                       │
```

### 3. Cancel/Void Flow

```
Client                 API                  Service              Authorize.Net
  │                     │                      │                       │
  │  POST /cancel       │                      │                       │
  │────────────────────►│                      │                       │
  │                     │  Get Order           │                       │
  │                     │  Validate State      │                       │
  │                     │─────────────────────►│  voidTransaction      │
  │                     │                      │──────────────────────►│
  │                     │                      │◄──────────────────────│
  │◄────────────────────│                      │                       │
  │  Order (cancelled)  │                      │                       │
```

### 4. Refund Flow

```
Client                 API                  Service              Authorize.Net
  │                     │                      │                       │
  │  POST /refund       │                      │                       │
  │────────────────────►│                      │                       │
  │                     │  Get Order           │                       │
  │                     │  Validate State      │                       │
  │                     │  Validate Amount     │                       │
  │                     │─────────────────────►│  refundTransaction    │
  │                     │                      │──────────────────────►│
  │                     │                      │◄──────────────────────│
  │◄────────────────────│  Update refunded_amt │                       │
  │  Order (refunded)   │                      │                       │
```

## Database Schema

### Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                           USERS                                  │
├─────────────────────────────────────────────────────────────────┤
│ PK │ id             │ UUID        │ Primary Key                 │
│    │ email          │ VARCHAR(255)│ Unique, Indexed             │
│    │ hashed_password│ VARCHAR(255)│ Bcrypt hash                 │
│    │ full_name      │ VARCHAR(255)│ Optional                    │
│    │ is_active      │ BOOLEAN     │ Default: true               │
│    │ created_at     │ TIMESTAMP   │ Auto-generated              │
│    │ updated_at     │ TIMESTAMP   │ Auto-updated                │
└────┴────────────────┴─────────────┴─────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                           ORDERS                                 │
├─────────────────────────────────────────────────────────────────┤
│ PK │ id             │ UUID        │ Primary Key                 │
│ FK │ user_id        │ UUID        │ References users.id         │
│    │ amount         │ DECIMAL(10,2)│ Order amount               │
│    │ currency       │ VARCHAR(3)  │ Default: USD                │
│    │ description    │ TEXT        │ Optional                    │
│    │ status         │ ENUM        │ Order status                │
│    │ refunded_amount│ DECIMAL(10,2)│ Default: 0                 │
│    │ authorize_net_transaction_id │ VARCHAR(50) │ Indexed       │
│    │ created_at     │ TIMESTAMP   │ Auto-generated              │
│    │ updated_at     │ TIMESTAMP   │ Auto-updated                │
└────┴────────────────┴─────────────┴─────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        TRANSACTIONS                              │
├─────────────────────────────────────────────────────────────────┤
│ PK │ id             │ UUID        │ Primary Key                 │
│ FK │ order_id       │ UUID        │ References orders.id        │
│    │ authorize_net_transaction_id │ VARCHAR(50) │ Indexed       │
│    │ transaction_type│ ENUM       │ Type of transaction         │
│    │ amount         │ DECIMAL(10,2)│ Transaction amount         │
│    │ status         │ ENUM        │ Transaction status          │
│    │ response_code  │ VARCHAR(10) │ Authorize.Net response code │
│    │ response_message│ TEXT       │ Response message            │
│    │ auth_code      │ VARCHAR(20) │ Authorization code          │
│    │ avs_result_code│ VARCHAR(10) │ AVS verification result     │
│    │ cvv_result_code│ VARCHAR(10) │ CVV verification result     │
│    │ error_code     │ VARCHAR(20) │ Error code if failed        │
│    │ error_message  │ TEXT        │ Error message if failed     │
│    │ raw_response   │ TEXT        │ Raw API response            │
│    │ created_at     │ TIMESTAMP   │ Auto-generated              │
└────┴────────────────┴─────────────┴─────────────────────────────┘
```

### Enums

#### OrderStatus
| Value | Description |
|-------|-------------|
| pending | Order created, awaiting payment |
| authorized | Payment authorized, not captured |
| completed | Payment captured successfully |
| cancelled | Order cancelled/voided |
| refunded | Fully refunded |
| partially_refunded | Partially refunded |
| failed | Payment failed |

#### TransactionType
| Value | Description |
|-------|-------------|
| authorize | Authorization only |
| capture | Capture of authorized payment |
| purchase | Auth + capture in one step |
| void | Cancellation/void |
| refund | Refund transaction |

#### TransactionStatus
| Value | Description |
|-------|-------------|
| success | Transaction successful |
| failure | Transaction failed |
| pending | Transaction pending |
| declined | Card declined |
| error | System error |

## Security Architecture

### Authentication Flow

```
┌──────────┐    ┌───────────┐    ┌──────────────┐    ┌──────────┐
│  Client  │    │   Login   │    │  Validate    │    │ Generate │
│          │───►│  Request  │───►│  Credentials │───►│   JWT    │
└──────────┘    └───────────┘    └──────────────┘    └────┬─────┘
                                                          │
     ┌────────────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────────────────────┐
│                      JWT Token                                │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  Header: { alg: "HS256", typ: "JWT" }                   │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  Payload: { sub: "user_id", email: "...", exp: "..." }  │ │
│  ├─────────────────────────────────────────────────────────┤ │
│  │  Signature: HMACSHA256(base64(header)+base64(payload))  │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

### Security Features

1. **Password Hashing**: Bcrypt with automatic salt
2. **JWT Tokens**: Short-lived tokens (30 minutes default)
3. **HTTPS**: Required in production
4. **CORS**: Configurable cross-origin policies
5. **Input Validation**: Pydantic schema validation
6. **SQL Injection Prevention**: SQLAlchemy ORM

## Technology Choices

### Why FastAPI?
- Async support for high concurrency
- Automatic OpenAPI documentation
- Built-in request validation with Pydantic
- High performance (comparable to Node.js)

### Why PostgreSQL?
- ACID compliance for financial data
- JSON support for flexible data storage
- Excellent async driver (asyncpg)
- Proven reliability at scale

### Why Authorize.Net SDK?
- Official SDK maintained by Authorize.Net
- Type-safe API interactions
- Sandbox support for testing
- Comprehensive error handling

## Deployment Architecture

### Docker Compose Setup

```
┌─────────────────────────────────────────────────────┐
│                Docker Network                        │
│                                                      │
│  ┌──────────────┐      ┌──────────────┐            │
│  │  payment_api │      │  payment_db  │            │
│  │  (FastAPI)   │─────►│ (PostgreSQL) │            │
│  │  Port: 8000  │      │  Port: 5432  │            │
│  └──────────────┘      └──────────────┘            │
│         │                                           │
│         │ (dev only)                                │
│         ▼                                           │
│  ┌──────────────┐                                   │
│  │   adminer    │                                   │
│  │  Port: 8080  │                                   │
│  └──────────────┘                                   │
│                                                      │
└─────────────────────────────────────────────────────┘
```

## Error Handling Strategy

### Error Response Format

```json
{
    "success": false,
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable error message",
        "response_code": "Authorize.Net response code (if applicable)"
    }
}
```

### Error Types

| Exception | HTTP Status | Description |
|-----------|-------------|-------------|
| PaymentException | 400 | Base payment error |
| AuthorizeNetError | 400 | Authorize.Net API error |
| TransactionNotFoundError | 404 | Transaction not found |
| OrderNotFoundError | 404 | Order not found |
| InvalidTransactionStateError | 400 | Invalid state transition |
| AuthenticationError | 401 | Auth failure |

