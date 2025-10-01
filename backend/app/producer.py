import json
import logging

from core.config import (
    get_connection,
    configure_logging,
    settings,
)

log = logging.getLogger(__name__)


def send_message(msg: dict):
    configure_logging(level=logging.WARNING)
    with get_connection() as connection:
        with connection.channel() as channel:
            msg_body = json.dumps(msg)
            channel.basic_publish(
                exchange=settings.broker.exchange,
                routing_key=settings.broker.routing_key,
                body=msg_body,
            )
            log.warning("Published message %s", msg_body)
