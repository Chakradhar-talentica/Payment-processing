"""
Capture service - Capture a previously authorized transaction.
"""
from authorizenet import apicontractsv1
from decimal import Decimal
from typing import Optional, Tuple

from app.services.authorize_net.client import authorize_net_client


def process_capture(
    transaction_id: str,
    amount: Optional[Decimal] = None
) -> Tuple[bool, dict]:
    """
    Capture a previously authorized transaction.
    
    This completes a two-step payment process by capturing funds
    from a prior authorization.
    
    Args:
        transaction_id: The Authorize.Net transaction ID from the authorization
        amount: Optional amount to capture (must be <= authorized amount)
                If not provided, captures the full authorized amount
        
    Returns:
        Tuple of (success, response_data)
    """
    # Create transaction request
    transaction_request = apicontractsv1.transactionRequestType()
    transaction_request.transactionType = "priorAuthCaptureTransaction"
    transaction_request.refTransId = transaction_id
    
    # Set amount if specified (for partial capture)
    if amount is not None:
        transaction_request.amount = str(amount)
    
    # Execute the transaction
    return authorize_net_client.execute_transaction(transaction_request)

