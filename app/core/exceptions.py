"""
Custom exception handlers for the application.
"""
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from typing import Optional


class PaymentException(Exception):
    """Base exception for payment-related errors."""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        status_code: int = status.HTTP_400_BAD_REQUEST
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(self.message)


class AuthorizeNetError(PaymentException):
    """Exception for Authorize.Net API errors."""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        response_code: Optional[str] = None,
        status_code: int = status.HTTP_400_BAD_REQUEST
    ):
        super().__init__(message, error_code, status_code)
        self.response_code = response_code


class TransactionNotFoundError(PaymentException):
    """Exception when a transaction is not found."""
    
    def __init__(self, transaction_id: str):
        super().__init__(
            message=f"Transaction not found: {transaction_id}",
            error_code="TRANSACTION_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND
        )


class OrderNotFoundError(PaymentException):
    """Exception when an order is not found."""
    
    def __init__(self, order_id: str):
        super().__init__(
            message=f"Order not found: {order_id}",
            error_code="ORDER_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND
        )


class InvalidTransactionStateError(PaymentException):
    """Exception for invalid transaction state transitions."""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="INVALID_TRANSACTION_STATE",
            status_code=status.HTTP_400_BAD_REQUEST
        )


class AuthenticationError(PaymentException):
    """Exception for authentication failures."""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(
            message=message,
            error_code="AUTHENTICATION_FAILED",
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class InsufficientFundsError(PaymentException):
    """Exception when payment is declined due to insufficient funds."""
    
    def __init__(self):
        super().__init__(
            message="Transaction declined: Insufficient funds",
            error_code="INSUFFICIENT_FUNDS",
            status_code=status.HTTP_402_PAYMENT_REQUIRED
        )


class CardDeclinedError(PaymentException):
    """Exception when a card is declined."""
    
    def __init__(self, reason: str = "Card declined"):
        super().__init__(
            message=f"Transaction declined: {reason}",
            error_code="CARD_DECLINED",
            status_code=status.HTTP_402_PAYMENT_REQUIRED
        )


class RefundError(PaymentException):
    """Exception for refund-related errors."""
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            error_code="REFUND_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST
        )


async def payment_exception_handler(
    request: Request,
    exc: PaymentException
) -> JSONResponse:
    """Handle PaymentException and return formatted JSON response."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message
            }
        }
    )


async def authorize_net_exception_handler(
    request: Request,
    exc: AuthorizeNetError
) -> JSONResponse:
    """Handle AuthorizeNetError and return formatted JSON response."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "response_code": exc.response_code
            }
        }
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """Handle unexpected exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred"
            }
        }
    )

