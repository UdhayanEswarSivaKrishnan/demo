"""Main application file for FastAPI server."""
from fastapi import FastAPI
from config.db import engine, Base, startup_event
from routers.read_data import router as read_data_router
from routers.create_data import router as create_data_router
from routers.token import router as token_router
# from routers.write_data import router as write_data_router
import sqlalchemy.exc

app = FastAPI(
    title="User Management API",
    description="API for managing users with authentication and data handling.",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)
app.include_router(read_data_router)
app.include_router(create_data_router)
app.include_router(token_router)


@app.get("/")
def root():
    try:
        startup_event()
        return {"message": "Welcome to the FastAPI server!", "db_status": "connected"}
    except sqlalchemy.exc.SQLAlchemyError as e:
        return {"message": "Database connection failed", "error": str(e)}

