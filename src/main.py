from fastapi import FastAPI
from src.routers import auth, task

app = FastAPI(
    title="Task Management API",
    description="A REST API for managing tasks with JWT authentication",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(task.router)

@app.get("/")
async def root():
    return {"message": "Task Management API is running!"}