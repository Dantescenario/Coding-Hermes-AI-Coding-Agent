import subprocess
from pathlib import Path


class TestRunner:

    def __init__(self, repository_root: Path):
        self.repository_root = repository_root.resolve()

    def run(
        self,
        command: list[str],
        timeout: int = 60,
    ) -> dict:

        try:

            result = subprocess.run(
                command,
                cwd=self.repository_root,
                capture_output=True,
                text=True,
                timeout=timeout,
            )

            return {
                "success": result.returncode == 0,
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }

        except subprocess.TimeoutExpired as error:

            return {
                "success": False,
                "return_code": None,
                "stdout": error.stdout or "",
                "stderr": (
                    error.stderr or
                    "Command timed out."
                ),
            }

        except Exception as error:

            return {
                "success": False,
                "return_code": None,
                "stdout": "",
                "stderr": str(error),
            }