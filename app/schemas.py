from typing import Literal
from pydantic import BaseModel, Field

TaskStatus = Literal["todo", "in_progress", "done"]

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)

class TaskUpdate(BaseModel):
    status: TaskStatus

class TaskOut(BaseModel):
    id: int
    title: str
    status: TaskStatus
    model_config = {"from_attributes": True}
