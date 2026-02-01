# app/schemas.py
from pydantic import BaseModel

class TaskCreate(BaseModel):
    payload: str
