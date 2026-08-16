from pathlib import Path


class TestDiscoveryService:

    def __init__(self, repository_root: Path):
        self.repository_root = repository_root.resolve()

    # ============================================================
    # Discover all possible test commands
    # ============================================================

    def discover(self) -> list[list[str]]:
        commands = []

        # --------------------------------------------------------
        # Pytest configuration
        # --------------------------------------------------------

        if self._has_file("pytest.ini"):
            commands.append(
                ["python", "-m", "pytest"]
            )

        if self._has_file("pyproject.toml"):
            commands.append(
                ["python", "-m", "pytest"]
            )

        if self._has_file("setup.cfg"):
            commands.append(
                ["python", "-m", "pytest"]
            )

        # --------------------------------------------------------
        # Python test files
        # --------------------------------------------------------

        test_files = self._discover_test_files()

        # --------------------------------------------------------
        # Direct Python test execution
        # --------------------------------------------------------

        for test_file in test_files:

            relative_path = test_file.relative_to(
                self.repository_root
            )

            commands.append(
                [
                    "python",
                    str(relative_path),
                ]
            )

        # --------------------------------------------------------
        # Node.js
        # --------------------------------------------------------

        if self._has_file("package.json"):
            commands.append(
                ["npm", "test"]
            )

        # --------------------------------------------------------
        # Remove duplicates
        # --------------------------------------------------------

        return self._remove_duplicates(commands)

    # ============================================================
    # Discover tests relevant to a changed file
    # ============================================================

    def discover_for_file(
        self,
        file_path: str,
    ) -> list[list[str]]:

        changed_file = self._resolve_file_path(
            file_path
        )

        test_files = self._discover_test_files()

        if not test_files:
            return []

        relevant_tests = []

        changed_name = changed_file.stem.lower()

        # --------------------------------------------------------
        # Score each test based on its relationship to the
        # changed file.
        # --------------------------------------------------------

        scored_tests = []

        for test_file in test_files:

            score = self._test_relevance_score(
                test_file=test_file,
                changed_file=changed_file,
                changed_name=changed_name,
            )

            if score > 0:
                scored_tests.append(
                    (
                        score,
                        test_file,
                    )
                )

        # Highest relevance first
        scored_tests.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        relevant_tests = [
            test_file
            for _, test_file in scored_tests
        ]

        # --------------------------------------------------------
        # Convert test files into commands
        # --------------------------------------------------------

        commands = []

        for test_file in relevant_tests:

            relative_path = test_file.relative_to(
                self.repository_root
            )

            commands.append(
                [
                    "python",
                    str(relative_path),
                ]
            )

        # --------------------------------------------------------
        # If pytest configuration exists, prefer pytest against
        # the relevant test files.
        # --------------------------------------------------------

        if self._has_pytest_configuration():

            pytest_commands = []

            for test_file in relevant_tests:

                relative_path = test_file.relative_to(
                    self.repository_root
                )

                pytest_commands.append(
                    [
                        "python",
                        "-m",
                        "pytest",
                        str(relative_path),
                    ]
                )

            return self._remove_duplicates(
                pytest_commands
            )

        return self._remove_duplicates(
            commands
        )

    # ============================================================
    # Get best test command
    # ============================================================

    def discover_best(
        self,
    ) -> list[str] | None:

        commands = self.discover()

        if not commands:
            return None

        return commands[0]

    # ============================================================
    # Get best test command for a changed file
    # ============================================================

    def discover_best_for_file(
        self,
        file_path: str,
    ) -> list[str] | None:

        commands = self.discover_for_file(
            file_path
        )

        if not commands:
            return None

        return commands[0]

    # ============================================================
    # Require a test command
    # ============================================================

    def require_test_command(
        self,
    ) -> list[str]:

        command = self.discover_best()

        if command is None:

            raise RuntimeError(
                "Coding Hermes could not discover "
                "a test command for this repository."
            )

        return command

    # ============================================================
    # Require a relevant test command
    # ============================================================

    def require_test_command_for_file(
        self,
        file_path: str,
    ) -> list[str]:

        command = self.discover_best_for_file(
            file_path
        )

        if command is None:

            raise RuntimeError(
                "Coding Hermes could not discover "
                f"a relevant test for '{file_path}'."
            )

        return command

    # ============================================================
    # Discover test files
    # ============================================================

    def _discover_test_files(self) -> list[Path]:

        test_files = set()

        for pattern in [
            "test_*.py",
            "*_test.py",
        ]:

            for path in self.repository_root.rglob(
                pattern
            ):

                if not path.is_file():
                    continue

                if self._is_ignored(path):
                    continue

                test_files.add(
                    path.resolve()
                )

        return sorted(
            test_files,
            key=lambda path: str(path),
        )

    # ============================================================
    # Calculate test relevance
    # ============================================================

    def _test_relevance_score(
        self,
        test_file: Path,
        changed_file: Path,
        changed_name: str,
    ) -> int:

        score = 0

        test_name = test_file.stem.lower()

        # --------------------------------------------------------
        # Direct filename relationship
        #
        # process_incoming.py
        # test_process_incoming.py
        # --------------------------------------------------------

        if (
            test_name == f"test_{changed_name}"
            or test_name == f"{changed_name}_test"
        ):
            score += 100

        # --------------------------------------------------------
        # Changed filename appears in test filename
        # --------------------------------------------------------

        elif changed_name in test_name:
            score += 75

        # --------------------------------------------------------
        # Test is in a directory related to changed file
        # --------------------------------------------------------

        try:

            changed_parent = changed_file.parent

            test_parent = test_file.parent

            if (
                changed_parent == test_parent
            ):
                score += 30

            elif (
                changed_parent in test_parent.parents
                or test_parent in changed_parent.parents
            ):
                score += 10

        except Exception:
            pass

        # --------------------------------------------------------
        # Inspect test contents for an import/reference to the
        # changed module.
        # --------------------------------------------------------

        try:

            content = test_file.read_text(
                encoding="utf-8"
            )

            if changed_name in content.lower():
                score += 50

            changed_filename = (
                changed_file.name.lower()
            )

            if changed_filename in content.lower():
                score += 25

        except (
            OSError,
            UnicodeDecodeError,
        ):
            pass

        return score

    # ============================================================
    # Resolve a repository-relative file path
    # ============================================================

    def _resolve_file_path(
        self,
        file_path: str,
    ) -> Path:

        path = Path(file_path)

        if path.is_absolute():

            return path.resolve()

        return (
            self.repository_root / path
        ).resolve()

    # ============================================================
    # Check pytest configuration
    # ============================================================

    def _has_pytest_configuration(self) -> bool:

        return any(
            self._has_file(filename)
            for filename in [
                "pytest.ini",
                "pyproject.toml",
                "setup.cfg",
            ]
        )

    # ============================================================
    # Check whether a file exists
    # ============================================================

    def _has_file(
        self,
        filename: str,
    ) -> bool:

        return (
            self.repository_root / filename
        ).exists()
        
    # ============================================================
    # Ignore directories
    # ============================================================

    def _is_ignored(
        self,
        path: Path,
    ) -> bool:

        ignored_directories = {
            ".git",
            ".venv",
            "venv",
            "env",
            "__pycache__",
            "node_modules",
            ".idea",
            ".vscode",
            "dist",
            "build",
        }

        return any(
            part in ignored_directories
            for part in path.parts
        )

    # ============================================================
    # Remove duplicate commands
    # ============================================================

    @staticmethod
    def _remove_duplicates(
        commands: list[list[str]],
    ) -> list[list[str]]:

        unique = []

        for command in commands:

            if command not in unique:
                unique.append(command)

        return unique