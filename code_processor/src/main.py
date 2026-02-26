import json
from typing import TYPE_CHECKING
import logging

import pika

from code_runner import CodeRunner
from config import (
    configure_logging,
    RabbitConfig,
    settings,
)

from db import Repository

if TYPE_CHECKING:
    from pika.adapters.blocking_connection import BlockingChannel
    from pika.spec import Basic, BasicProperties

log = logging.getLogger(__name__)
log.setLevel(logging.DEBUG)


class BrokerConsumer:
    def __init__(
        self,
        config: RabbitConfig,
    ):
        self.config = config

    def convert_byte_msg_to_json(self, message: bytes):
        body_str = message.decode("utf-8")
        return json.loads(body_str)

    @classmethod
    def generate_json_response(cls, res, exc):
        return {
            "status": "success" if exc == "" else "error",
            "output": res,
            "error_message": exc,
        }

    def run_users_code(self, msg_body: dict):
        res = exc = ""
        try:
            res, exc = CodeRunner.execute(
                msg_body.get("code"), msg_body.get("compiler")
            )
        except ValueError as e:
            log.warning(str(e))
            res = ""
            exc = str(e)
        result = self.generate_json_response(res, exc)
        return result

    def commit_user_result(self, result: dict, task_id: int):
        try:
            result_id = Repository.create_result(**result)
            Repository.complete_task(task_id, result_id)
        except Exception as e:
            log.exception("Unexpected error while processing message: %s", e)
            return False
        return True

    def process_new_message(
        self,
        channel: "BlockingChannel",
        method: "Basic.Deliver",
        properties: "BasicProperties",
        body: bytes,
    ):
        msg_body = self.convert_byte_msg_to_json(body)
        log.debug("ch: %s", channel)
        log.debug("method: %s", method)
        log.debug("properties: %s", properties)
        log.debug("body: %s", body)
        result = self.run_users_code(msg_body)
        is_commited = self.commit_user_result(result, msg_body["id"])
        if is_commited:
            channel.basic_ack(delivery_tag=method.delivery_tag)
            log.info("Message processed successfully")

    def consume_messages(self) -> None:
        with pika.BlockingConnection(
            parameters=self.config.connection_params
        ) as connection:
            log.info("Created connection: %s", connection)
            with connection.channel() as channel:
                log.info("Created channel: %s", channel)
                channel.queue_declare(queue=self.config.routing_key, durable=True)
                channel.basic_consume(
                    queue=self.config.routing_key,
                    on_message_callback=self.process_new_message,
                )
                channel.start_consuming()


def main():
    configure_logging(level=logging.DEBUG)
    noisy = (
        "pika",
        "pika.adapters",
        "pika.adapters.utils",
        "pika.adapters.utils.io_services_utils",
        "pika.connection",
    )
    for name in noisy:
        logger = logging.getLogger(name)
        logger.setLevel(logging.WARNING)
        logger.propagate = False
    consumer = BrokerConsumer(settings.broker)
    consumer.consume_messages()


if __name__ == "__main__":
    main()
