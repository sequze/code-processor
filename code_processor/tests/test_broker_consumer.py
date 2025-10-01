from json import JSONDecodeError
import pytest
from pytest_mock import MockerFixture

from main import BrokerConsumer
from config import RabbitConfig, configure_logging
import logging

configure_logging(logging.DEBUG)
logger = logging.getLogger(__name__)


@pytest.fixture
def broker_consumer():
    return BrokerConsumer(
        RabbitConfig(
            host="",
            port=5672,
            username="",
            password="",
            exchange="",
            routing_key="",
        )
    )


msg1 = """
{
  "id": 123455,
  "code": "print(\\"Hello World\\")",
  "compiler": "python"
}
"""


class TestBroker:
    @pytest.mark.parametrize(
        "message, status",
        [
            (msg1, True),
            ('{ "id": 123', False),
        ],
    )
    def test_decode_json(self, message, status, broker_consumer):
        try:
            broker_consumer.convert_byte_msg_to_json(message.encode())
        except JSONDecodeError as e:
            logger.warning(f"JSON decode error. String: {message}, error: {e}")
            if status:
                pytest.fail()
        assert True

    def test_run_code_func_success(self, broker_consumer, mocker: MockerFixture):
        mocker.patch("main.CodeRunner.execute", return_value=("output", ""))
        msg = {"code": "print(1)", "compiler": "python"}
        result = broker_consumer.run_users_code(msg)
        assert result["status"] == "success"
        assert result["output"] == "output"

    def test_run_code_func_fail(self, broker_consumer, mocker: MockerFixture):
        mocker.patch("main.CodeRunner.execute", side_effect=ValueError("Some Error"))
        result = broker_consumer.run_users_code(
            {"code": "print(1)", "compiler": "python"}
        )
        assert result["status"] == "error"
        assert "error_message" in result
