from pydantic import BaseModel, ConfigDict

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    salary: float | None = None
    role: str | None = None
    dept: str | None = None

    model_config = ConfigDict(from_attributes=True)