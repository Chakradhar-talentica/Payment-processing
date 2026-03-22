# Testing Strategy

## Overview

This document outlines the testing strategy for the Payment Processing System. Our goal is to achieve at least 60% code coverage while ensuring critical payment flows are thoroughly tested.

## Testing Pyramid

```
                    /\
                   /  \
                  / E2E \
                 /  Tests \
                /----------\
               /            \
              / Integration  \
             /    Tests       \
            /------------------\
           /                    \
          /     Unit Tests       \
         /________________________\
```

## Test Categories

### 1. Unit Tests

**Coverage Target: 70%+**

Unit tests focus on individual functions, methods, and classes in isolation.

#### Areas Covered:
- **Security Utilities** (`test_security.py`)
  - Password hashing and verification
  - JWT token creation and validation
  - Token expiration handling

- **Schema Validation** (`test_schemas.py`)
  - Card number validation
  - Expiration date format validation
  - Amount validation
  - Email validation

- **Model Logic** (`test_models.py`)
  - Order state transitions
  - Transaction status checks
  - Remaining amount calculations

- **Authorize.Net Service** (`test_authorize_net.py`)
  - Client initialization
  - Payment object creation
  - Transaction request building

### 2. Integration Tests

**Coverage Target: 50%+**

Integration tests verify that components work together correctly.

#### Areas Covered:
- **API Endpoints**
  - Authentication flow (register, login)
  - Payment operations (purchase, authorize, capture, cancel)
  - Refund operations (full, partial)
  - Query operations (orders, transactions)

- **Database Operations**
  - CRUD operations for all models
  - Relationship integrity
  - Transaction rollback on errors

### 3. Mock Testing

All Authorize.Net API calls are mocked in tests to:
- Avoid hitting the sandbox during automated tests
- Test various response scenarios (success, decline, errors)
- Ensure consistent test results

## Test Fixtures

### Shared Fixtures (conftest.py)

| Fixture | Description |
|---------|-------------|
| `async_engine` | Async SQLAlchemy engine for test database |
| `async_session` | Async database session |
| `client` | FastAPI test client |
| `test_user` | Pre-created user for authenticated tests |
| `auth_token` | JWT token for test user |
| `auth_headers` | Authorization headers dict |
| `test_order` | Completed order for testing |
| `authorized_order` | Authorized order for capture/cancel tests |
| `test_transaction` | Transaction record for testing |
| `mock_authorize_net_success` | Success response mock |
| `mock_authorize_net_failure` | Failure response mock |
| `valid_card_data` | Test card information |
| `valid_billing_data` | Test billing address |

## Test Scenarios

### Authentication Tests

| Test | Description | Expected Result |
|------|-------------|-----------------|
| `test_register_user_success` | Register with valid data | 201 Created |
| `test_register_user_duplicate_email` | Register with existing email | 400 Bad Request |
| `test_login_success` | Login with correct credentials | 200 OK with token |
| `test_login_wrong_password` | Login with wrong password | 401 Unauthorized |

### Payment Tests

| Test | Description | Expected Result |
|------|-------------|-----------------|
| `test_purchase_success` | Purchase with valid card | 201 Created, order completed |
| `test_purchase_failure` | Purchase with declined card | 400 Bad Request |
| `test_authorize_success` | Authorize payment | 201 Created, order authorized |
| `test_capture_success` | Capture authorized order | 200 OK, order completed |
| `test_capture_invalid_state` | Capture completed order | 400 Bad Request |
| `test_cancel_success` | Cancel authorized order | 200 OK, order cancelled |

### Refund Tests

| Test | Description | Expected Result |
|------|-------------|-----------------|
| `test_refund_success` | Full refund | 200 OK, order refunded |
| `test_partial_refund_success` | Partial refund | 200 OK, order partially refunded |
| `test_refund_exceeds_amount` | Refund more than order | 400 Bad Request |
| `test_refund_invalid_state` | Refund unauthorized order | 400 Bad Request |

## Mocking Strategy

### Authorize.Net Mocks

```python
# Example mock structure
mock_success = (True, {
    "success": True,
    "transaction_id": "12345678",
    "response_code": "1",
    "response_message": "This transaction has been approved.",
    "auth_code": "ABC123",
    ...
})
```

### Mock Response Types

| Response Type | Use Case |
|---------------|----------|
| `successful_purchase` | Test successful payment flow |
| `successful_authorize` | Test authorization flow |
| `successful_capture` | Test capture flow |
| `successful_void` | Test cancellation flow |
| `successful_refund` | Test refund flow |
| `declined_card` | Test card decline handling |
| `invalid_card_number` | Test validation errors |
| `insufficient_funds` | Test specific decline reason |
| `api_error` | Test API error handling |
| `authentication_error` | Test credential errors |

## Running Tests

### Basic Test Run

```bash
pytest
```

### With Coverage

```bash
pytest --cov=app --cov-report=html
```

### Specific Test File

```bash
pytest tests/unit/test_payments.py
```

### Specific Test Case

```bash
pytest tests/unit/test_payments.py::TestPurchaseEndpoint::test_purchase_success
```

### Verbose Output

```bash
pytest -v
```

## Coverage Requirements

| Module | Minimum Coverage |
|--------|-----------------|
| `app/core/security.py` | 80% |
| `app/core/exceptions.py` | 60% |
| `app/models/` | 70% |
| `app/schemas/` | 70% |
| `app/services/authorize_net/` | 60% |
| `app/api/v1/endpoints/` | 60% |
| **Overall** | **60%** |

## Continuous Integration

### Pre-commit Checks

1. Run linting (flake8, black)
2. Run type checking (mypy)
3. Run unit tests
4. Check coverage threshold

### CI Pipeline

```yaml
# Example GitHub Actions workflow
- name: Run Tests
  run: |
    pytest --cov=app --cov-report=xml --cov-fail-under=60
```

## Best Practices

1. **Isolation**: Each test should be independent and not rely on other tests
2. **Cleanup**: Use fixtures with proper teardown to clean up test data
3. **Naming**: Use descriptive test names that explain the scenario
4. **Documentation**: Document complex test scenarios with docstrings
5. **Mocking**: Mock external services to ensure test reliability
6. **Assertions**: Use specific assertions with clear error messages
7. **Edge Cases**: Test boundary conditions and error scenarios

## Test Data Management

### Test Cards (Authorize.Net Sandbox)

| Card Type | Number | Expected Result |
|-----------|--------|-----------------|
| Visa | 4111111111111111 | Approved |
| MasterCard | 5424000000000015 | Approved |
| American Express | 370000000000002 | Approved |
| Visa | 4222222222222 | Declined |

### Test Amounts

| Amount | Expected Result |
|--------|-----------------|
| $0.01 - $99999.99 | Normal processing |
| $0.00 | Validation error |
| Negative | Validation error |

