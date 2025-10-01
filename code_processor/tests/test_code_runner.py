import json
import os.path
from subprocess import CompletedProcess
import shutil
import pytest
from pytest_mock import MockFixture
from code_runner import CodeRunner
from config import LANG_CONFIGS, RunConfig, configure_logging
import tempfile
import logging

log = logging.getLogger(__name__)
configure_logging(10)

with open("tests/mock_codes.json") as f:
    data = json.load(f)
    code_success_fixtures: list[dict[str, str]] = data["success"]
    code_fail_fixtures: list[dict[str, str]] = data["fail"]


class TestCodeRunner:
    """
    Test functions:
        create_source_file(tmpdir: str, config, code: str)
        run_users_code(config: RunConfig, tmpdir: str)
        execute(code: str, compiler: str)
    """

    @pytest.mark.parametrize(
        "run_config",
        LANG_CONFIGS.values(),
    )
    def test_create_source_file(self, run_config: RunConfig):
        with tempfile.TemporaryDirectory() as tmpdir:
            code = "Test code"
            path = CodeRunner.create_source_file(tmpdir, run_config, code)
            assert os.path.isfile(path)
            with open(path, "r") as f:
                assert f.read() == code

    @pytest.mark.parametrize(
        "run_config, output, err, return_code",
        # Return code: 0 - success, 1 - error
        [
            pytest.param(
                LANG_CONFIGS["python"], "Test output", "", 0, id="Test without compile"
            ),
            pytest.param(
                LANG_CONFIGS["gcc"], "Test output", "", 0, id="Test with compile"
            ),
            pytest.param(
                LANG_CONFIGS["clang"],
                "Test output",
                "Unknown class",
                1,
                id="Test with error on compile",
            ),
            pytest.param(
                LANG_CONFIGS["python"],
                "Test output",
                "AttributeError",
                1,
                id="Test with error not on compile",
            ),
        ],
    )
    def test_run_users_code_success(
        self, mocker: MockFixture, run_config, output, err, return_code
    ):
        with tempfile.TemporaryDirectory() as tmpdir:
            mocked_obj = mocker.patch(
                "code_runner.CodeRunner.run_command_in_docker",
                return_value=CompletedProcess(
                    (),
                    return_code,
                    output,
                    err,
                ),
            )
            result = CodeRunner.run_users_code(run_config, tmpdir)
            mocked_obj.assert_called()
            assert result[0] == output
            assert result[1] == err

    @pytest.mark.parametrize(
        "code, compiler, result", [i.values() for i in code_success_fixtures]
    )
    @pytest.mark.skipif(shutil.which("docker") is None, reason="Docker is not available")
    def test_execute_no_mock(self, code, compiler, result):
        out, exc = CodeRunner.execute(code, compiler)
        assert exc == ""
        assert out == result

    @pytest.mark.parametrize("code, compiler", [i.values() for i in code_fail_fixtures])
    @pytest.mark.skipif(shutil.which("docker") is None, reason="Docker is not available")
    def test_execute_fail(self, code, compiler):
        out, exc = CodeRunner.execute(code, compiler)
        assert exc != ""
