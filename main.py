from dataclasses import asdict

from fastapi import FastAPI, HTTPException

from models import Task
from schemas import TaskCreate, TaskResponse, TaskUpdate

app = FastAPI()

# in-memory state
tasks: dict[int, Task] = {}


@app.post("/tasks", response_model=TaskResponse)
def create_task(task_in: TaskCreate):
    # pydantic -> dict (serialization as the bridge)
    data = task_in.model_dump()

    task_id = len(tasks) + 1
    task = Task(task_id=task_id, **data)
    tasks[task_id] = task

    # dataclass -> dict -> TaskResponse
    return TaskResponse(**asdict(task))


@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks():
    return [TaskResponse(**asdict(task)) for task in tasks.values()]


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    del tasks[task_id]
    return {"message": f"Task {task_id} deleted successfully"}


@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_update: TaskUpdate):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    # only the fields that were sent
    update_data = task_update.model_dump(exclude_unset=True)

    old_task = tasks[task_id]
    merged = {**asdict(old_task), **update_data}

    # frozen -> create a new instance and replace the old one
    new_task = Task(**merged)
    tasks[task_id] = new_task

    return TaskResponse(**asdict(new_task))


import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
