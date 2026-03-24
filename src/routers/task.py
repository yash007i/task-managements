from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.database import get_db
from src.dependencies import get_current_user
from src.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from src.models.task import StatusEnum, PriorityEnum
from src.services import task_service

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if not task_data:
        raise HTTPException(status_code=400, detail="Task data is required")
    
    if not current_user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return await task_service.create_task(db, task_data, current_user.id)


@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    status: Optional[StatusEnum] = Query(None, description="Filter by status"),
    priority: Optional[PriorityEnum] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search by title"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await task_service.get_all_tasks(
        db,
        owner_id=current_user.id,
        status=status,
        priority=priority,
        search=search,
        page=page,
        page_size=page_size
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    task = await task_service.get_task_by_id(db, task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
 

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    task = await task_service.update_task(db, task_id, task_data, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or not yours")
    return task


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    deleted = await task_service.delete_task(db, task_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found or not yours")