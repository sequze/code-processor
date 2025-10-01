import subprocess
import tempfile
import os
import logging

from config import LANG_CONFIGS, RunConfig

log = logging.getLogger(__name__)


class CodeRunner:
    @classmethod
    def create_source_file(cls, tmpdir: str, config: RunConfig, code: str) -> str:
        filepath = os.path.join(tmpdir, config.filename)
        log.debug("Writing to %s", filepath)
        with open(filepath, "w") as f:
            f.write(code)
        return filepath

    @classmethod
    def get_docker_command(cls, dir: str):
        return [
            "docker",
            "run",
            "--rm",
            "-v",
            f"{dir}:/app",  # монтируем код
            "-w",
            "/app",  # рабочая директория
            "code-runner",
        ]

    @classmethod
    def run_command_in_docker(
        cls, tmpdir: str, cmd: list
    ) -> subprocess.CompletedProcess:
        docker_cmd = cls.get_docker_command(tmpdir)
        log.debug("Docker command: %s", " ".join(docker_cmd + cmd))
        return subprocess.run(docker_cmd + cmd, capture_output=True, text=True)

    @classmethod
    def get_lang_config(cls, code: str, compiler: str) -> RunConfig:
        if compiler not in LANG_CONFIGS:
            raise ValueError(f"Unknown compiler {compiler}")
        return LANG_CONFIGS[compiler]

    @classmethod
    def run_users_code(cls, config: RunConfig, tmpdir: str):
        if config.compile_cmd:
            # compile
            comp = cls.run_command_in_docker(tmpdir, config.compile_cmd)
            if comp.returncode != 0:  # Compile Error
                return comp.stdout, comp.stderr
        result = cls.run_command_in_docker(tmpdir, config.run_cmd)
        log.debug("Docker result: %s\n%s", result.stdout, result.stderr)
        return result.stdout, result.stderr

    @classmethod
    def execute(cls, code: str, compiler: str):
        with tempfile.TemporaryDirectory() as tmpdir:
            config = cls.get_lang_config(code, compiler)
            cls.create_source_file(tmpdir, config, code)

            return cls.run_users_code(config, tmpdir)


if __name__ == "__main__":
    res = CodeRunner.execute('print("Hello World")', "python")
    print(res)
    print(type(res))
    print("Hello World\n" == res)
