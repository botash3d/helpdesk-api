import hashlib
import secrets

import argon2
from argon2.exceptions import VerificationError, VerifyMismatchError

pwd_hasher = argon2.PasswordHasher()

def hash_password(password:str)->str:
    hashed_password=pwd_hasher.hash(password)
    return hashed_password

def verify_password(hashed_pass:str,password:str)->bool:
    try:    
        pwd_hasher.verify(hashed_pass,password)
        return True
    except(VerificationError,VerifyMismatchError):
        return False

def hash_token(raw_token:str)->str:
    """Fast, non-slow hash for high-entropy random tokens (refresh tokens, API keys).
    Not for passwords - see hash_password for that."""
    return hashlib.sha256(raw_token.encode()).hexdigest()

def generate_raw_token()->str:
    """Cryptographically secure random token for refresh tokens / session tokens."""
    return secrets.token_urlsafe(32)

