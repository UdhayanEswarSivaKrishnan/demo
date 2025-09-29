""""Router for handling token generation and user authentication."""
from starlette import status
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from config.db import get_db
from services.token_handler import authenticate_user, create_access_token

router = APIRouter(
    prefix= "/auth",
    tags=["auth"]
)

@router.post("/token", status_code=status.HTTP_201_CREATED)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Endpoint to authenticate a user and provide a token."""
    user = authenticate_user(db, form_data.username, form_data.password)
    if user:
        token = create_access_token(user.username, user.id, expire_delta=timedelta(minutes=30))
        return {"access_token": token, "token_type": "bearer"}
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")

