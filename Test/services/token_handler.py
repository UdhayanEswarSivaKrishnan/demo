"""Module for handling token-related operations."""
from datetime import datetime, timedelta, timezone
from jose import jwt
from starlette import status
from fastapi import Depends, HTTPException
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models.user import User
from fastapi.security import OAuth2PasswordBearer

SECRET_KEY = "290808293b5f4e6a9c3f1c4e8b7a6d5c"
ALGORITHM = "HS256"

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

def authenticate_user(db: Session, username: str, password: str):
    """
    Authenticate a user by username and password.
    """
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    # the db password is hashed so write code to verify the hashed password
    bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    if not bcrypt_context.verify(password, user.password):
        return False
    return user

def create_access_token(username: str, user_id: int, expire_delta: timedelta):
    """
    Create a JWT access token.
    """
    to_encode = {"sub": username}
    expires = datetime.now(timezone.utc) + expire_delta
    to_encode.update({"exp": expires, "id": user_id})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token

async def get_current_user(token: str = Depends(oauth2_bearer)):
    """
    Get the current user from the token.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")
        return {"username": username, "id": user_id}
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=401, detail="Token has expired") from exc
    except jwt.JWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
    
    