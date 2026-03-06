import pytest
from uuid import uuid4
from app.models.task import TaskCreate, TaskUpdate
from app.repositories.memory import InMemoryTaskRepository


@pytest.fixture
def repo():
    return InMemoryTaskRepository()


class TestCreate:
    def test_creates_task_with_correct_fields(self, repo):
        task = repo.create(TaskCreate(title="Test", description="Desc"))

        assert task.title == "Test"
        assert task.description == "Desc"
        assert task.completed is False
        assert task.id is not None
        assert task.created_at is not None

    def test_creates_multiple_tasks_with_unique_ids(self, repo):
        t1 = repo.create(TaskCreate(title="Task 1"))
        t2 = repo.create(TaskCreate(title="Task 2"))

        assert t1.id != t2.id


class TestGetById:
    def test_returns_existing_task(self, repo):
        task = repo.create(TaskCreate(title="Find me"))

        found = repo.get_by_id(task.id)

        assert found is not None
        assert found.id == task.id

    def test_returns_none_for_unknown_id(self, repo):
        assert repo.get_by_id(uuid4()) is None


class TestGetAll:
    def test_returns_empty_list_initially(self, repo):
        assert repo.get_all() == []

    def test_returns_all_tasks(self, repo):
        repo.create(TaskCreate(title="A"))
        repo.create(TaskCreate(title="B"))

        assert len(repo.get_all()) == 2

    def test_filters_by_completed(self, repo):
        repo.create(TaskCreate(title="Done", completed=True))
        repo.create(TaskCreate(title="Not done", completed=False))

        completed = repo.get_all(completed=True)
        assert len(completed) == 1
        assert completed[0].title == "Done"

    def test_pagination(self, repo):
        for i in range(5):
            repo.create(TaskCreate(title=f"Task {i}"))

        page = repo.get_all(limit=2, offset=1)
        assert len(page) == 2

    def test_sorted_by_created_at(self, repo):
        repo.create(TaskCreate(title="First"))
        repo.create(TaskCreate(title="Second"))

        tasks = repo.get_all()
        assert tasks[0].created_at <= tasks[1].created_at


class TestUpdate:
    def test_updates_fields(self, repo):
        task = repo.create(TaskCreate(title="Old"))

        updated = repo.update(task.id, TaskUpdate(title="New", completed=True))

        assert updated.title == "New"
        assert updated.completed is True

    def test_partial_update_preserves_other_fields(self, repo):
        task = repo.create(TaskCreate(title="Keep", description="Also keep"))

        updated = repo.update(task.id, TaskUpdate(completed=True))

        assert updated.title == "Keep"
        assert updated.description == "Also keep"
        assert updated.completed is True

    def test_updates_updated_at(self, repo):
        task = repo.create(TaskCreate(title="Test"))

        updated = repo.update(task.id, TaskUpdate(title="Changed"))

        assert updated.updated_at >= task.updated_at

    def test_returns_none_for_unknown_id(self, repo):
        assert repo.update(uuid4(), TaskUpdate(title="X")) is None


class TestDelete:
    def test_deletes_existing_task(self, repo):
        task = repo.create(TaskCreate(title="Delete me"))

        assert repo.delete(task.id) is True
        assert repo.get_by_id(task.id) is None

    def test_returns_false_for_unknown_id(self, repo):
        assert repo.delete(uuid4()) is False
