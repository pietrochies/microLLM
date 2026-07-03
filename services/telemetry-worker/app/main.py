import json
import logging
import os
import time

import pika


RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
TELEMETRY_QUEUE = os.getenv("TELEMETRY_QUEUE", "agent.telemetry")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("telemetry-worker")


def main() -> None:
    while True:
        try:
            consume_events()
        except pika.exceptions.AMQPConnectionError as error:
            logger.warning("RabbitMQ indisponivel, tentando novamente em 5s: %s", error)
            time.sleep(5)


def consume_events() -> None:
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    channel.queue_declare(queue=TELEMETRY_QUEUE, durable=True)
    channel.basic_qos(prefetch_count=1)

    logger.info("Aguardando eventos na fila %s", TELEMETRY_QUEUE)

    def handle_message(channel, method, properties, body) -> None:
        event = json.loads(body.decode("utf-8"))
        logger.info("Evento recebido: %s", json.dumps(event, ensure_ascii=False))
        channel.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=TELEMETRY_QUEUE, on_message_callback=handle_message)
    channel.start_consuming()


if __name__ == "__main__":
    main()
