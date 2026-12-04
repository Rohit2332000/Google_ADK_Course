from typing import Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Todo API")

# In-memory storage
todos_db: dict[int, dict] = {}
_next_id: int = 1

def reset_db():
    global _next_id
    todos_db.clear()
    _next_id = 1

class TodoCreate(BaseModel):
    title: str
    description: str = ""
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class TodoResponse(BaseModel):
    id: int
    title: str
    description: str = ""
    completed: bool = False

@app.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    global _next_id
    todo_data = {
        "id": _next_id,
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed,
    }
    todos_db[_next_id] = todo_data
    _next_id += 1
    return todo_data

@app.get("/todos", response_model=list[TodoResponse])
def list_todos():
    return list(todos_db.values())

@app.get("/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todos_db[todo_id]

@app.put("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    # Support for both Pydantic v1 and v2
    dump_func = getattr(todo_update, "model_dump", todo_update.dict)
    update_data = dump_func(exclude_unset=True)
    
    todos_db[todo_id].update(update_data)
    return todos_db[todo_id]

@app.delete("/todos/{todo_id}", response_model=TodoResponse)
def delete_todo(todo_id: int):
    if todo_id not in todos_db:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todos_db.pop(todo_id)
