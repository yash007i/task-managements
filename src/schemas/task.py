from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Annotated
from src.models.task import PriorityEnum, StatusEnum

# What we expect when creating a task
class TaskCreate(BaseModel):
    title: Annotated[str, Field(..., min_length=1, max_length=100)]
    description: Annotated[Optional[str], Field(..., max_length=500)] = None
    priority: PriorityEnum = PriorityEnum.medium
    status: StatusEnum = StatusEnum.todo
    due_date: Optional[datetime] = None

# What we expect when updating — all fields optional
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    status: Optional[StatusEnum] = None
    due_date: Optional[datetime] = None

# What we send back
class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: PriorityEnum
    status: StatusEnum
    due_date: Optional[datetime]
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}