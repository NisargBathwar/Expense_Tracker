from pwdlib import PasswordHash
import os
from dotenv import load_dotenv
from datetime import timedelta , timezone , datetime
import jwt

password_hash = PasswordHash.recommended()

def hash_password(password):
    return password_hash.hash(password)

def verify_password(plain_password , hased_password):
    return password_hash.verify(plain_password , hased_password)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 

def create_access_token(data : dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})

    return jwt.encode(to_encode , SECRET_KEY , algorithm=ALGORITHM)





