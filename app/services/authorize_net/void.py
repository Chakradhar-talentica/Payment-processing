"""
Void service - Cancel a transaction before capture/settlement.
"""
from authorizenet import apicontractsv1
from typing import Tuple

from app.services.authorize_net.client import authorize_net_client


def process_void(transaction_id: str) -> Tuple[bool, dict]:
    """
    Void (cancel) a transaction before it has been settled.
    
    This can be used to cancel:
    - An authorized transaction before capture
    - A captured transaction before settlement (typically same-day)
    
    Once a transaction has settled (usually at end of business day),
    it cannot be voided and must be refunded instead.
    
    Args:
        transaction_id: The Authorize.Net transaction ID to void
        
    Returns:
        Tuple of (success, response_data)
    """
    # Create transaction request
    transaction_request = apicontractsv1.transactionRequestType()
    transaction_request.transactionType = "voidTransaction"
    transaction_request.refTransId = transaction_id
    
    # Execute the transaction
    return authorize_net_client.execute_transaction(transaction_request)

