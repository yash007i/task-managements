from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from src.models.task import Task, StatusEnum, PriorityEnum
from src.schemas.task import TaskCreate, TaskUpdate
from typing import Optional
from fastapi import HTTPException

async def create_task(db: AsyncSession, task_data: TaskCreate, owner_id: int):
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=task_data.status,
        due_date=task_data.due_date,
        owner_id=owner_id
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task

async def get_all_tasks(
    db: AsyncSession,
    owner_id: int,
    status: Optional[StatusEnum] = None,
    priority: Optional[PriorityEnum] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 10
):
    query = select(Task).where(Task.owner_id == owner_id)

    if status:
        query = query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)
    if search:
        query = query.where(Task.title.ilike(f"%{search}%"))

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    return result.scalars().all()

async def get_task_by_id(db: AsyncSession, task_id: int, owner_id: int):
    result = await db.execute(
        select(Task).where(
            and_(Task.id == task_id, Task.owner_id == owner_id)
        )
    )
    return result.scalar_one_or_none()

async def update_task(db: AsyncSession, task_id: int, task_data: TaskUpdate, owner_id: int):
    task = await get_task_by_id(db, task_id, owner_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    await db.commit()
    await db.refresh(task)
    return task

async def delete_task(db: AsyncSession, task_id: int, owner_id: int):
    task = await get_task_by_id(db, task_id, owner_id)
    if not task:
        return False

    await db.delete(task)
    await db.commit()
    return True