import asyncio
import json
import logging
import os
from typing import Any

import pika


RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
TELEMETRY_QUEUE = os.getenv("TELEMETRY_QUEUE", "agent.telemetry")

logger = logging.getLogger(__name__)


async def publish_chat_completed(event: dict[str, Any]) -> None:
    try:
        await asyncio.wait_for(asyncio.to_thread(_publish_event, event), timeout=3.0)
    except Exception as error:
        logger.warning("telemetry_publish_failed: %s", error)


def _publish_event(event: dict[str, Any]) -> None:
    parameters = pika.URLParameters(RABBITMQ_URL)
    parameters.socket_timeout = 2
    parameters.blocked_connection_timeout = 2

    connection = pika.BlockingConnection(parameters)
    try:
        channel = connection.channel()
        channel.queue_declare(queue=TELEMETRY_QUEUE, durable=True)
        channel.basic_publish(
            exchange="",
            routing_key=TELEMETRY_QUEUE,
            body=json.dumps(event).encode("utf-8"),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2,
            ),
        )
    finally:
        connection.close()
