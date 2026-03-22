# Test Report

## Summary

This document contains the unit test coverage report for the Payment Processing System.

**Test Run Date**: March 19, 2026  
**Python Version**: 3.14.3  
**Test Framework**: pytest 9.0.2

## Coverage Overview

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| **Total Coverage** | 62.69% | ≥60% | ✅ PASSED |
| **Total Statements** | 855 | - | - |
| **Statements Covered** | 536 | - | - |
| **Statements Missing** | 319 | - | - |

## Test Results Summary

| Test Category | Tests | Passed | Failed | Status |
|---------------|-------|--------|--------|--------|
| Security Tests | 10 | 10 | 0 | ✅ |
| Model Tests | 16 | 16 | 0 | ✅ |
| Schema Tests | 19 | 19 | 0 | ✅ |
| Authorize.Net Tests | 7 | 7 | 0 | ✅ |
| **Total** | **52** | **52** | **0** | **✅ PASSED** |

## Module Coverage Breakdown

| Module | Statements | Missing | Coverage | Status |
|--------|------------|---------|----------|--------|
| `app/__init__.py` | 0 | 0 | 100% | ✅ |
| `app/api/__init__.py` | 2 | 0 | 100% | ✅ |
| `app/api/deps.py` | 34 | 22 | 35% | ⚠️ |
| `app/api/v1/__init__.py` | 2 | 0 | 100% | ✅ |
| `app/api/v1/endpoints/__init__.py` | 0 | 0 | 100% | ✅ |
| `app/api/v1/endpoints/auth.py` | 36 | 20 | 44% | ⚠️ |
| `app/api/v1/endpoints/payments.py` | 95 | 73 | 23% | ⚠️ |
| `app/api/v1/endpoints/refunds.py` | 54 | 36 | 33% | ⚠️ |
| `app/api/v1/endpoints/transactions.py` | 63 | 42 | 33% | ⚠️ |
| `app/api/v1/router.py` | 12 | 0 | 100% | ✅ |
| `app/core/__init__.py` | 4 | 0 | 100% | ✅ |
| `app/core/config.py` | 22 | 0 | 100% | ✅ |
| `app/core/exceptions.py` | 40 | 16 | 60% | ✅ |
| `app/core/security.py` | 34 | 0 | 100% | ✅ |
| `app/db/__init__.py` | 2 | 0 | 100% | ✅ |
| `app/db/session.py` | 38 | 21 | 45% | ⚠️ |
| `app/main.py` | 32 | 11 | 66% | ✅ |
| `app/models/__init__.py` | 4 | 0 | 100% | ✅ |
| `app/models/order.py` | 41 | 1 | 98% | ✅ |
| `app/models/transaction.py` | 43 | 1 | 98% | ✅ |
| `app/models/user.py` | 18 | 1 | 94% | ✅ |
| `app/schemas/__init__.py` | 3 | 0 | 100% | ✅ |
| `app/schemas/payment.py` | 82 | 5 | 94% | ✅ |
| `app/schemas/user.py` | 16 | 0 | 100% | ✅ |
| `app/services/__init__.py` | 0 | 0 | 100% | ✅ |
| `app/services/authorize_net/__init__.py` | 7 | 0 | 100% | ✅ |
| `app/services/authorize_net/authorize.py` | 15 | 9 | 40% | ⚠️ |
| `app/services/authorize_net/capture.py` | 11 | 6 | 45% | ⚠️ |
| `app/services/authorize_net/client.py` | 102 | 29 | 72% | ✅ |
| `app/services/authorize_net/purchase.py` | 15 | 9 | 40% | ⚠️ |
| `app/services/authorize_net/refund.py` | 20 | 13 | 35% | ⚠️ |
| `app/services/authorize_net/void.py` | 8 | 4 | 50% | ⚠️ |

## Test Execution Output

```
============================= test session starts ==============================
platform darwin -- Python 3.14.3, pytest-9.0.2, pluggy-1.6.0
plugins: anyio-4.12.1, asyncio-1.3.0, cov-7.0.0
collected 52 items

tests/unit/test_security.py .......... [ 19%]
tests/unit/test_models.py ................ [ 50%]
tests/unit/test_schemas.py ................... [ 86%]
tests/unit/test_authorize_net.py ....... [100%]

============================= 52 passed in 2.84s ===============================
```

## Coverage Analysis

### High Coverage Areas (>80%)
- **Core Security Module** (100%): Complete coverage of JWT and password functions
- **Schema Validation** (94-100%): Comprehensive input validation testing
- **Models** (94-98%): Strong business logic coverage

### Areas for Improvement
- **API Endpoints** (23-44%): Integration tests would improve coverage
- **Authorize.Net Service Functions** (35-50%): Real API calls are mocked

## Running Tests

```bash
# Run all tests with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_security.py -v

# Generate coverage report
pytest --cov=app --cov-report=term-missing
```

---

*Report Generated: March 19, 2026*
*Coverage Tool: pytest-cov 7.0.0*

