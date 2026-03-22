"""
Authorize.Net SDK client configuration and utilities.
"""
from authorizenet import apicontractsv1
from authorizenet.apicontrollers import createTransactionController
from decimal import Decimal
from typing import Optional, Tuple
import json

from app.core.config import settings
from app.core.exceptions import AuthorizeNetError


class AuthorizeNetClient:
    """
    Authorize.Net SDK client wrapper.
    Handles authentication and common operations.
    """
    
    def __init__(self):
        """Initialize the Authorize.Net client with credentials."""
        self.api_login_id = settings.AUTHORIZE_NET_API_LOGIN_ID
        self.transaction_key = settings.AUTHORIZE_NET_TRANSACTION_KEY
        self.is_sandbox = settings.AUTHORIZE_NET_SANDBOX
    
    def get_merchant_auth(self) -> apicontractsv1.merchantAuthenticationType:
        """
        Create merchant authentication object.
        
        Returns:
            Merchant authentication object for API requests
        """
        merchant_auth = apicontractsv1.merchantAuthenticationType()
        merchant_auth.name = self.api_login_id
        merchant_auth.transactionKey = self.transaction_key
        return merchant_auth
    
    def create_payment_type(
        self,
        card_number: str,
        expiration_date: str,
        cvv: str
    ) -> apicontractsv1.paymentType:
        """
        Create a payment type object from card details.
        
        Args:
            card_number: Credit card number
            expiration_date: Expiration date in MMYY format
            cvv: Card security code
            
        Returns:
            Payment type object for transactions
        """
        credit_card = apicontractsv1.creditCardType()
        credit_card.cardNumber = card_number
        credit_card.expirationDate = expiration_date
        credit_card.cardCode = cvv
        
        payment = apicontractsv1.paymentType()
        payment.creditCard = credit_card
        
        return payment
    
    def create_billing_address(
        self,
        first_name: str,
        last_name: str,
        address: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        zip_code: Optional[str] = None,
        country: Optional[str] = "US"
    ) -> apicontractsv1.customerAddressType:
        """
        Create a billing address object.
        
        Args:
            first_name: Customer first name
            last_name: Customer last name
            address: Street address
            city: City
            state: State/Province
            zip_code: Postal code
            country: Country code
            
        Returns:
            Customer address object
        """
        billing = apicontractsv1.customerAddressType()
        billing.firstName = first_name
        billing.lastName = last_name
        
        if address:
            billing.address = address
        if city:
            billing.city = city
        if state:
            billing.state = state
        if zip_code:
            billing.zip = zip_code
        if country:
            billing.country = country
            
        return billing
    
    def create_order_info(
        self,
        order_id: str,
        description: Optional[str] = None
    ) -> apicontractsv1.orderType:
        """
        Create an order information object.
        
        Args:
            order_id: Unique order identifier
            description: Order description
            
        Returns:
            Order type object
        """
        order = apicontractsv1.orderType()
        order.invoiceNumber = str(order_id)[:20]  # Max 20 chars
        
        if description:
            order.description = description[:255]  # Max 255 chars
            
        return order
    
    def execute_transaction(
        self,
        transaction_request: apicontractsv1.transactionRequestType
    ) -> Tuple[bool, dict]:
        """
        Execute a transaction request against Authorize.Net API.
        
        Args:
            transaction_request: The transaction request to execute
            
        Returns:
            Tuple of (success, response_data)
            
        Raises:
            AuthorizeNetError: If API communication fails
        """
        # Create the controller
        create_transaction_request = apicontractsv1.createTransactionRequest()
        create_transaction_request.merchantAuthentication = self.get_merchant_auth()
        create_transaction_request.transactionRequest = transaction_request
        
        controller = createTransactionController(create_transaction_request)
        
        # Set sandbox/production environment
        if self.is_sandbox:
            controller.setenvironment("https://apitest.authorize.net/xml/v1/request.api")
        else:
            controller.setenvironment("https://api.authorize.net/xml/v1/request.api")
        
        # Execute the request
        controller.execute()
        response = controller.getresponse()
        
        # Parse the response
        return self._parse_response(response)
    
    def _parse_response(self, response) -> Tuple[bool, dict]:
        """
        Parse Authorize.Net API response.
        
        Args:
            response: Raw API response
            
        Returns:
            Tuple of (success, parsed_response_data)
        """
        result = {
            "success": False,
            "transaction_id": None,
            "response_code": None,
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": None,
            "error_message": None,
            "raw_response": None
        }
        
        if response is None:
            result["error_message"] = "No response from Authorize.Net"
            return False, result
        
        # Store raw response for debugging
        try:
            result["raw_response"] = str(response)
        except:
            pass
        
        # Check if response was successful
        if response.messages.resultCode == "Ok":
            if hasattr(response, 'transactionResponse') and response.transactionResponse:
                trans_response = response.transactionResponse
                
                # Check transaction response code
                if hasattr(trans_response, 'responseCode'):
                    result["response_code"] = str(trans_response.responseCode)
                    
                    # Response code 1 = Approved
                    if trans_response.responseCode == "1":
                        result["success"] = True
                        
                        if hasattr(trans_response, 'transId'):
                            result["transaction_id"] = str(trans_response.transId)
                        if hasattr(trans_response, 'authCode'):
                            result["auth_code"] = str(trans_response.authCode)
                        if hasattr(trans_response, 'avsResultCode'):
                            result["avs_result_code"] = str(trans_response.avsResultCode)
                        if hasattr(trans_response, 'cvvResultCode'):
                            result["cvv_result_code"] = str(trans_response.cvvResultCode)
                        
                        # Get response message
                        if hasattr(trans_response, 'messages') and trans_response.messages:
                            result["response_message"] = trans_response.messages.message[0].description
                    else:
                        # Transaction was declined or had an error
                        result["success"] = False
                        
                        if hasattr(trans_response, 'errors') and trans_response.errors:
                            error = trans_response.errors.error[0]
                            result["error_code"] = str(error.errorCode)
                            result["error_message"] = str(error.errorText)
                        elif hasattr(trans_response, 'messages') and trans_response.messages:
                            result["response_message"] = trans_response.messages.message[0].description
        else:
            # API-level error
            result["success"] = False
            
            if hasattr(response, 'transactionResponse') and response.transactionResponse:
                trans_response = response.transactionResponse
                
                if hasattr(trans_response, 'errors') and trans_response.errors:
                    error = trans_response.errors.error[0]
                    result["error_code"] = str(error.errorCode)
                    result["error_message"] = str(error.errorText)
            
            if not result["error_message"] and response.messages.message:
                result["error_code"] = response.messages.message[0].code
                result["error_message"] = response.messages.message[0].text
        
        return result["success"], result


# Global client instance
authorize_net_client = AuthorizeNetClient()

