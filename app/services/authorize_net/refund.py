"""
Refund service - Full and partial refunds.
"""
from authorizenet import apicontractsv1
from decimal import Decimal
from typing import Optional, Tuple

from app.services.authorize_net.client import authorize_net_client


def process_refund(
    transaction_id: str,
    amount: Decimal,
    last_four: str
) -> Tuple[bool, dict]:
    """
    Process a refund for a previously captured/settled transaction.
    
    Refunds can only be processed on transactions that have been settled.
    For unsettled transactions, use void instead.
    
    Args:
        transaction_id: The Authorize.Net transaction ID to refund
        amount: Amount to refund (for partial refund, specify less than original)
        last_four: Last four digits of the card used in the original transaction
        
    Returns:
        Tuple of (success, response_data)
    """
    # Create credit card with just the last four digits
    # Authorize.Net requires the last four for refunds
    credit_card = apicontractsv1.creditCardType()
    credit_card.cardNumber = last_four
    credit_card.expirationDate = "XXXX"  # Masked expiration for refunds
    
    payment = apicontractsv1.paymentType()
    payment.creditCard = credit_card
    
    # Create transaction request
    transaction_request = apicontractsv1.transactionRequestType()
    transaction_request.transactionType = "refundTransaction"
    transaction_request.amount = str(amount)
    transaction_request.payment = payment
    transaction_request.refTransId = transaction_id
    
    # Execute the transaction
    return authorize_net_client.execute_transaction(transaction_request)


def process_full_refund(
    transaction_id: str,
    original_amount: Decimal,
    last_four: str
) -> Tuple[bool, dict]:
    """
    Process a full refund for the entire transaction amount.
    
    Args:
        transaction_id: The Authorize.Net transaction ID to refund
        original_amount: The original transaction amount
        last_four: Last four digits of the card used
        
    Returns:
        Tuple of (success, response_data)
    """
    return process_refund(
        transaction_id=transaction_id,
        amount=original_amount,
        last_four=last_four
    )


def process_partial_refund(
    transaction_id: str,
    refund_amount: Decimal,
    last_four: str
) -> Tuple[bool, dict]:
    """
    Process a partial refund for a specific amount.
    
    Args:
        transaction_id: The Authorize.Net transaction ID to refund
        refund_amount: Amount to refund (must be less than original)
        last_four: Last four digits of the card used
        
    Returns:
        Tuple of (success, response_data)
    """
    return process_refund(
        transaction_id=transaction_id,
        amount=refund_amount,
        last_four=last_four
    )

