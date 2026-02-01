# app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
async def read_root():
    html_content = """
    <html>
        <head>
            <title>Rmq scs </title>
        </head>
        <body>
            <h1>Probably I should add Swagger...</h1>
            <h2>API:</h2>
            <h2>POST /tasks</h2>
            <h3>Request body</h3>
            <p>{
              "payload": "any arbitrary string"
            }</p>
            <h3>Response</h3>
            <p>{
              "task_id": "uuid"
            }</p>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)
