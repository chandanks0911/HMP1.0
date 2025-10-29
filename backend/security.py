from passlib.context import CryptContext
from datetime import datetime, timedelta
# import jwt
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from fastapi import Depends, HTTPException

SECRET_KEY = "12345678901234567890123456789012"  # Change this to a secure key
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------- Password Hashing --------
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# -------- JWT Token --------
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        print("Token has expired")
        return None
    except jwt.InvalidTokenError:
        print("Invalid token")
        return None
    
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        phone: str = payload.get("sub")
        db_name: str = payload.get("db_name")
        print("dahnjo;wbfj;awdbnjl;wdhjl;d sdjadwip;awdi widgidwhfowd",db_name)
        if phone is None or db_name is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return {"phone": phone, "db_name": db_name}
        # return {"phone": phone, "db_name": f"db_{phone}"}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token or expired token")