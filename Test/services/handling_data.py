"""Service to handle data operations for User entity."""

from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models.user import User
from schemas.create_user_request import UserCreate


def get_all_users(db: Session):
    """
    Retrieve all users from the database.
    """
    return db.query(User).all()

def get_user_by_id(db: Session, user_id: int):
    """
    Retrieve a user by their ID.
    """
    return db.query(User).filter(User.id == user_id).first()

def create_user(db:Session, user_data: UserCreate):
    """
    Create a new user in the database.
    """
    bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_password = bcrypt_context.hash(user_data.password)
    user_data.password = hashed_password

    data_model = User(
        username=user_data.username,
        email=user_data.email,
        salary=user_data.salary,
        role=user_data.role,
        dept=user_data.dept,
        password=user_data.password
    )

    db.add(data_model)
    db.commit()

def update_user(db: Session, user_id: int, update_data: dict):
    """
    Update an existing user in the database.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
    return user

def delete_user(db: Session, user_id: int):
    """
    Delete a user from the database.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user

