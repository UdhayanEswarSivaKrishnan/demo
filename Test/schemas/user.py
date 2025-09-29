from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    salary: float | None = None
    role: str | None = None
    dept: str | None = None

    model_config = ConfigDict(from_attributes=True)



    