"""
Authorize service - Auth only (hold funds).
"""
from authorizenet import apicontractsv1
from decimal import Decimal
from typing import Optional, Tuple

from app.services.authorize_net.client import authorize_net_client
from app.schemas.payment import CardInfo, BillingAddress


def process_authorize(
    amount: Decimal,
    card: CardInfo,
    order_id: str,
    description: Optional[str] = None,
    billing: Optional[BillingAddress] = None
) -> Tuple[bool, dict]:
    """
    Process an authorize-only transaction (hold funds without capturing).
    
    This places a hold on the customer's card for the specified amount.
    The funds must be captured later using a capture transaction.
    Authorization holds typically expire after 7-30 days depending on the card issuer.
    
    Args:
        amount: Amount to authorize
        card: Card information
        order_id: Unique order identifier
        description: Optional transaction description
        billing: Optional billing address
        
    Returns:
        Tuple of (success, response_data)
    """
    # Create payment type from card info
    payment = authorize_net_client.create_payment_type(
        card_number=card.card_number,
        expiration_date=card.expiration_date,
        cvv=card.cvv
    )
    
    # Create transaction request
    transaction_request = apicontractsv1.transactionRequestType()
    transaction_request.transactionType = "authOnlyTransaction"
    transaction_request.amount = str(amount)
    transaction_request.payment = payment
    
    # Add order information
    transaction_request.order = authorize_net_client.create_order_info(
        order_id=order_id,
        description=description
    )
    
    # Add billing address if provided
    if billing:
        transaction_request.billTo = authorize_net_client.create_billing_address(
            first_name=billing.first_name,
            last_name=billing.last_name,
            address=billing.address,
            city=billing.city,
            state=billing.state,
            zip_code=billing.zip_code,
            country=billing.country
        )
    
    # Execute the transaction
    return authorize_net_client.execute_transaction(transaction_request)

