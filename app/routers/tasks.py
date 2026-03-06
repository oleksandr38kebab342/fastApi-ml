from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.task import Task, TaskCreate, TaskUpdate
from app.services.task_service import TaskService
from app.dependencies import get_task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_data: TaskCreate, service: TaskService = Depends(get_task_service)):
    return service.create_task(task_data)


@router.get("", response_model=List[Task])
def get_tasks(
    completed: Optional[bool] = None,
    limit: int = 100,
    offset: int = 0,
    service: TaskService = Depends(get_task_service)
):
    return service.get_tasks(completed, limit, offset)


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: UUID, service: TaskService = Depends(get_task_service)):
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=Task)
def update_task(task_id: UUID, task_data: TaskUpdate, service: TaskService = Depends(get_task_service)):
    task = service.update_task(task_id, task_data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: UUID, service: TaskService = Depends(get_task_service)):
    if not service.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
