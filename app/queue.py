# app/queue.py
import aio_pika
import os

RABBIT_URL = os.getenv("RABBIT_URL")

async def publish_task(task_id: str):
    connection = await aio_pika.connect_robust(RABBIT_URL)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue("tasks", durable=True)

        await channel.default_exchange.publish(
            aio_pika.Message(body=task_id.encode()),
            routing_key=queue.name,
        )
