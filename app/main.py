# app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_session, engine, Base, close_engine
from app.models import Task
from app.queue import publish_task
from app.schemas import TaskCreate


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # shutdown
    await close_engine()

app = FastAPI(lifespan=lifespan)


@app.post("/tasks")
async def create_task(
    data: TaskCreate,
    session: AsyncSession = Depends(get_session),
):
    task = Task(payload=data.payload)
    session.add(task)
    await session.commit()

    await publish_task(task.id)

    return {"task_id": task.id}

