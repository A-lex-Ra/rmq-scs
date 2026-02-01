# app/worker.py
import asyncio
import random
import aio_pika
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import async_session
from app.models import Task
import os
import signal

RABBIT_URL = os.getenv("RABBIT_URL")

shutdown_event = asyncio.Event()


def handle_shutdown():
    shutdown_event.set()


async def process_task(task_id: str):
    async with async_session() as session:
        task = await session.get(Task, task_id)
        if not task:
            return

        task.status = "processing"
        await session.commit()

        await asyncio.sleep(random.randint(2, 5))

        task.status = "done"
        task.result = f"Processed payload: {task.payload}"
        await session.commit()


async def main():
    connection = await aio_pika.connect_robust(RABBIT_URL)

    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue("tasks", durable=True)
        async with queue.iterator() as q:
            async for message in q:
                async with message.process():
                    task_id = message.body.decode()
                    await process_task(task_id)


if __name__ == "__main__":
    asyncio.run(main())
