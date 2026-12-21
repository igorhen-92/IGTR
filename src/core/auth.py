import os
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# Institutional Grade Security Constants
SECRET_KEY = os.getenv("IGTR_JWT_SECRET", "")  # Definida no ambiente; nunca no código
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

security = HTTPBearer()

class SecurityManager:
    """Zero-Trust Authentication Core for IGTR V8.3."""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        if not SECRET_KEY:
            raise HTTPException(status_code=503, detail="Autenticação não configurada")
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> Dict:
        if not SECRET_KEY:
            raise HTTPException(status_code=503, detail="Autenticação não configurada")
        token = credentials.credentials
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get("sub")
            role: str = payload.get("role")
            if username is None or role is None:
                raise HTTPException(status_code=401, detail="Invalid Institutional Token: Missing Claims")
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Institutional Token Expired")
        except jwt.JWTError:
            raise HTTPException(status_code=401, detail="Invalid Institutional Token: Verification Failed")

    @staticmethod
    def check_role(token_data: Dict, required_role: str):
        if token_data.get("role") != required_role and token_data.get("role") != "ADMIN":
            raise HTTPException(status_code=403, detail=f"Forbidden: {required_role} role required")
        return True

# Mock User DB for Phase 8 Prep
# Usuários e senhas vêm do ambiente. Sem a variável, o usuário não existe e o login falha.
INSTITUTIONAL_USERS = {}
if os.getenv("IGTR_COUNCIL_PASSWORD"):
    INSTITUTIONAL_USERS["council_dir"] = {"password": os.getenv("IGTR_COUNCIL_PASSWORD"), "role": "COUNCIL"}
if os.getenv("IGTR_ADMIN_PASSWORD"):
    INSTITUTIONAL_USERS["admin_root"] = {"password": os.getenv("IGTR_ADMIN_PASSWORD"), "role": "ADMIN"}
