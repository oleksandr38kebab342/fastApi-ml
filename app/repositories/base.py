from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from app.models.task import Task, TaskCreate, TaskUpdate


class TaskRepositoryInterface(ABC):
    @abstractmethod
    def create(self, task_data: TaskCreate) -> Task:
        pass

    @abstractmethod
    def get_by_id(self, task_id: UUID) -> Optional[Task]:
        pass

    @abstractmethod
    def get_all(self, completed: Optional[bool] = None, limit: int = 100, offset: int = 0) -> List[Task]:
        pass

    @abstractmethod
    def update(self, task_id: UUID, task_data: TaskUpdate) -> Optional[Task]:
        pass

    @abstractmethod
    def delete(self, task_id: UUID) -> bool:
        pass
