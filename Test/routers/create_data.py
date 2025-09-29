"""Router for creating data (e.g., creating a new user)."""

from starlette import status
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from config.db import get_db
from services.handling_data import create_user
from schemas.create_user_request import UserCreate 

router = APIRouter(
    prefix="/create",
    tags=["create"]
)

@router.post("/create_user" ,status_code=status.HTTP_201_CREATED)
def create_user_data(create_user_request: UserCreate,db: Session = Depends(get_db)):
    """Endpoint to create a new user."""
    try:
        return create_user(db,create_user_request)
        # return {"message": "User created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
