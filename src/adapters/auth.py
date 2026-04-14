import os

class SecurityLayer:
    """Epic 6.5: Remote Commands Zero-Trust Auth"""
    SECRET = os.getenv("JWT_SECRET", "local_testing_secret")
    
    @staticmethod
    def validate_request(token):
        if not token:
            print("❌ Error 401 Unauthorized")
            return False
        if token != SecurityLayer.SECRET:
            print("❌ Error 403 Forbidden: Signature mismatch")
            return False
            
        print("✅ Auth Accepted.")
        return True
