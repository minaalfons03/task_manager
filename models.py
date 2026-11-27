from dataclasses import dataclass


# internal data carrier -> frozen so it can't be changed after creation
@dataclass(frozen=True)
class Task:
    task_id: int
    title: str
    priority: str
    description: str
    status: str = "pending"
