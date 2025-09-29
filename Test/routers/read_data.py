"""Router for reading user data."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from services.handling_data import get_all_users, get_user_by_id
from config.db import get_db
from typing import List
from schemas.user import UserOut
from fastapi import HTTPException
from starlette import status

router = APIRouter(
    prefix="/read",
    tags=["read"]
)

@router.get("/all_users", response_model=List[UserOut], status_code=status.HTTP_200_OK)
def read_all_users(db: Session = Depends(get_db)):
    """
    Endpoint to retrieve all users from the database.
    """
    
    return get_all_users(db)

@router.get("/user/{user_id}", response_model=UserOut)
def read_user_by_id(user_id: int, db: Session = Depends(get_db)):
    """
    Endpoint to retrieve a user by their ID.
    """
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


    

