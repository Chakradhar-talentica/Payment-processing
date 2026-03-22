"""
Mock Authorize.Net API responses for testing.
"""


class MockAuthorizeNetResponses:
    """Collection of mock Authorize.Net API responses."""
    
    @staticmethod
    def successful_purchase():
        """Mock successful purchase response."""
        return (True, {
            "success": True,
            "transaction_id": "60123456789",
            "response_code": "1",
            "response_message": "This transaction has been approved.",
            "auth_code": "ABC123",
            "avs_result_code": "Y",
            "cvv_result_code": "M",
            "error_code": None,
            "error_message": None,
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def successful_authorize():
        """Mock successful authorization response."""
        return (True, {
            "success": True,
            "transaction_id": "60123456790",
            "response_code": "1",
            "response_message": "This transaction has been approved.",
            "auth_code": "DEF456",
            "avs_result_code": "Y",
            "cvv_result_code": "M",
            "error_code": None,
            "error_message": None,
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def successful_capture():
        """Mock successful capture response."""
        return (True, {
            "success": True,
            "transaction_id": "60123456791",
            "response_code": "1",
            "response_message": "This transaction has been approved.",
            "auth_code": "GHI789",
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": None,
            "error_message": None,
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def successful_void():
        """Mock successful void response."""
        return (True, {
            "success": True,
            "transaction_id": "60123456792",
            "response_code": "1",
            "response_message": "This transaction has been approved.",
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": None,
            "error_message": None,
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def successful_refund():
        """Mock successful refund response."""
        return (True, {
            "success": True,
            "transaction_id": "60123456793",
            "response_code": "1",
            "response_message": "This transaction has been approved.",
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": None,
            "error_message": None,
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def declined_card():
        """Mock declined card response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": "2",
            "response_message": "This transaction has been declined.",
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "2",
            "error_message": "This transaction has been declined.",
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def invalid_card_number():
        """Mock invalid card number response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": "3",
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "6",
            "error_message": "The credit card number is invalid.",
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def expired_card():
        """Mock expired card response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": "3",
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "8",
            "error_message": "The credit card has expired.",
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def insufficient_funds():
        """Mock insufficient funds response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": "2",
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "2",
            "error_message": "Insufficient funds.",
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def api_error():
        """Mock API error response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": None,
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "E00003",
            "error_message": "The 'AnetApi/xml/v1/schema/AnetApiSchema.xsd:amount' element is invalid.",
            "raw_response": "Mock response"
        })
    
    @staticmethod
    def authentication_error():
        """Mock authentication error response."""
        return (False, {
            "success": False,
            "transaction_id": None,
            "response_code": None,
            "response_message": None,
            "auth_code": None,
            "avs_result_code": None,
            "cvv_result_code": None,
            "error_code": "E00007",
            "error_message": "User authentication failed due to invalid authentication values.",
            "raw_response": "Mock response"
        })


# Test card numbers for Authorize.Net Sandbox
TEST_CARDS = {
    "visa_success": "4111111111111111",
    "visa_declined": "4222222222222",
    "mastercard_success": "5424000000000015",
    "amex_success": "370000000000002",
    "discover_success": "6011000000000012",
    "jcb_success": "3088000000000017",
}

# Test response codes
RESPONSE_CODES = {
    "approved": "1",
    "declined": "2",
    "error": "3",
    "held_for_review": "4",
}

# AVS result codes
AVS_CODES = {
    "match": "Y",
    "no_match": "N",
    "not_supported": "U",
    "not_applicable": "P",
}

# CVV result codes
CVV_CODES = {
    "match": "M",
    "no_match": "N",
    "not_processed": "P",
    "not_present": "S",
    "issuer_unable": "U",
}

