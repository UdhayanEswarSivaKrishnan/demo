# FastAPI User Management Project

## Directory Structure

```
Demo/Test/
├── config/
│   ├── config.py
│   ├── db.py
│   └── __init__.py
├── main.py
├── models/
│   └── user.py
├── routers/
│   ├── create_data.py
│   ├── read_data.py
│   └── token.py
├── schemas/
│   ├── create_user_request.py
│   └── user.py
├── services/
│   ├── handling_data.py
│   └── token_handler.py
├── .env
└── __pycache__/
```

## Code Flow Overview

1. **Configuration (`config/config.py`)**
   - Loads environment variables and database settings using Pydantic.
   - Constructs the database URL for SQLAlchemy.

2. **Database Setup (`config/db.py`)**
   - Creates the SQLAlchemy engine and session factory.
   - Provides a dependency (`get_db`) for FastAPI routes to access the database.
   - Defines a `startup_event` function to check DB connectivity.

3. **Model Definition (`models/user.py`)**
   - Defines the `User` SQLAlchemy model with fields: id, username, email, salary, role, dept, password.

4. **Schema (`schemas/user.py`)**
   - Defines the Pydantic model `UserOut` for API responses.

5. **Service Layer (`services/handling_data.py`)**
   - Implements business logic for retrieving users from the database.

6. **Routers (`routers/read_data.py`, `routers/create_data.py`, `routers/token.py`)**
    - Defines API endpoints for reading, creating, and authenticating users.

7. **Main Application (`main.py`)**
    - Initializes FastAPI, creates tables, includes routers, and provides a root endpoint that checks DB connection.

---

## Line-by-Line Explanation

### main.py
```python
"""Main application file for FastAPI server."""
from fastapi import FastAPI
from config.db import engine, Base, startup_event
from routers.read_data import router as read_data_router
from routers.create_data import router as create_data_router
from routers.token import router as token_router

app = FastAPI(
    title="User Management API",
    description="API for managing users with authentication and data handling.",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)  # Creates tables in DB
app.include_router(read_data_router)   # Adds user read routes
app.include_router(create_data_router) # Adds user create routes
app.include_router(token_router)       # Adds authentication routes

@app.get("/")
def root():
    try:
        startup_event()  # Checks DB connection
        return {"message": "Welcome to the FastAPI server!", "db_status": "connected"}
    except sqlalchemy.exc.SQLAlchemyError as e:
        return {"message": "Database connection failed", "error": str(e)}
```

### config/config.py
```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    MYSQL_USER: str
    MYSQL_PASSWORD: str
    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_DB: str = "fastapi_demo"
    DATABASE_URL: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    @property
    def db_url(self) -> str:
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}?charset=utf8mb4"
        )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.DATABASE_URL = self.db_url
settings = Settings()
```
- Loads DB credentials from `.env` and builds the connection string.

### config/db.py
```python
"""Database configuration and session management."""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

DATABASE_URL = settings.DATABASE_URL
engine = create_engine(settings.db_url, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def startup_event():
    from sqlalchemy.exc import OperationalError
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        print("Database connection successful.")
    except OperationalError as e:
        print("Database connection failed:", e)
```
- Sets up DB engine, session, and base class for models.
- Provides a dependency for DB access in routes.
- Checks DB connection on startup.

### models/user.py
```python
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
```
- Defines the user table schema.

### schemas/user.py
```python
from pydantic import BaseModel
class UserOut(BaseModel):
    id: int
    username: str
    email: str
    salary: float | None = None
    role: str | None = None
    dept: str | None = None
    model_config = ConfigDict(from_attributes=True)
```
- Pydantic schema for user API responses.

### services/handling_data.py
```python
"""Service to handle data operations for User entity."""
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models.user import User
from schemas.create_user_request import UserCreate

def get_all_users(db: Session):
    return db.query(User).all()

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def create_user(db:Session, user_data: UserCreate):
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
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
```
- Business logic for user CRUD operations.
### services/token_handler.py
```python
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
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    if not bcrypt_context.verify(password, user.password):
        return False
    return user

def create_access_token(username: str, user_id: int, expire_delta: timedelta):
    to_encode = {"sub": username}
    expires = datetime.now(timezone.utc) + expire_delta
    to_encode.update({"exp": expires, "id": user_id})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token

async def get_current_user(token: str = Depends(oauth2_bearer)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")
        return {"username": username, "id": user_id}
    except jwt.ExpiredSignatureError as exc:
        # Handle expired token
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired") from exc
```
- Handles authentication, password hashing, and JWT token creation/validation.

### routers/read_data.py
```python
"""Router for reading user data."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from services.handling_data import get_all_users, get_user_by_id
from config.db import get_db
from typing import List
from schemas.user import UserOut
from starlette import status

router = APIRouter(
    prefix="/read",
    tags=["read"]
)

@router.get("/all_users", response_model=List[UserOut], status_code=status.HTTP_200_OK)
def read_all_users(db: Session = Depends(get_db)):
    return get_all_users(db)

@router.get("/user/{user_id}", response_model=UserOut)
def read_user_by_id(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```
- Endpoints for reading all users and a user by ID.
### routers/create_data.py
```python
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

@router.post("/create_user", status_code=status.HTTP_201_CREATED)
def create_user_data(create_user_request: UserCreate, db: Session = Depends(get_db)):
    try:
        return create_user(db, create_user_request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
```
- Endpoint for creating a new user.
### routers/token.py
```python
"""Router for handling token generation and user authentication."""
from starlette import status
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from config.db import get_db
from services.token_handler import authenticate_user, create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

@router.post("/token", status_code=status.HTTP_201_CREATED)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if user:
        token = create_access_token(user.username, user.id, expire_delta=timedelta(minutes=30))
        return {"access_token": token, "token_type": "bearer"}
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate user")
```
- Endpoint for user authentication and token generation.

---

## How the Code Flows
## How the Code Flows
- App starts, loads config, sets up DB, creates tables.
- API requests to `/read/all_users` and `/read/user/{user_id}` go to the router, which uses the service to fetch users from DB and returns them as Pydantic models.
- API requests to `/create/create_user` go to the router, which uses the service to create a new user.
- API requests to `/auth/token` go to the router, which authenticates the user and returns a JWT token.
- The root route `/` checks DB connection and returns a status message.

## How to Run
1. Set up your `.env` file with DB credentials.
2. Install dependencies: `pip install fastapi sqlalchemy pydantic pymysql passlib python-jose starlette`
3. Start the server: `uvicorn main:app --reload`

---

Feel free to expand this README with more endpoints, business logic, or setup instructions as your project grows.
