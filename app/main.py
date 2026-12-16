from fastapi import FastAPI

from app import models
from app.database import engine
from app.routers import auth, tasks

app = FastAPI(title="To-Do App")

app.include_router(auth.router)
app.include_router(tasks.router)
