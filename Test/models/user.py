"""SQLAlchemy model for User entity."""
from sqlalchemy import Column, Integer, String, Float
from config.db import Base

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    salary = Column(Float, nullable=True)
    role = Column(String(50), nullable=True)
    dept = Column(String(50), nullable=True)
    password = Column(String(255), nullable=False)
