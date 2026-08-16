from pathlib import Path

from app.services.repository_scanner import RepositoryScanner
from app.services.retriever import Retriever
from app.services.code_change_service import CodeChangeService
from app.services.code_modification_service import (
    CodeModificationService,
)
from app.services.repair_service import RepairService
from app.services.test_discovery_service import (
    TestDiscoveryService,
)
from app.services.llm_service import LLMService


class AgentService:

    def __init__(
        self,
        repository_root: Path,
        repository_scanner: RepositoryScanner,
        retriever: Retriever,
        code_change_service: CodeChangeService,
        modification_service: CodeModificationService,
        repair_service: RepairService,
        test_discovery_service: TestDiscoveryService,
        llm_service: LLMService,
    ):

        self.repository_root = (
            repository_root.resolve()
        )

        self.repository_scanner = (
            repository_scanner
        )

        self.retriever = retriever

        self.code_change_service = (
            code_change_service
        )

        self.modification_service = (
            modification_service
        )

        self.repair_service = (
            repair_service
        )

        self.test_discovery_service = (
            test_discovery_service
        )

        self.llm_service = llm_service

    # ============================================================
    # Main Agent
    # ============================================================

    def run(
        self,
        request: str,
    ) -> dict:

        print("\n" + "=" * 60)
        print("CODING HERMES AGENT")
        print("=" * 60)

        print("\nUser request:")
        print(request)

        # ========================================================
        # 1. Repository scan
        # ========================================================

        print("\n" + "=" * 60)
        print("REPOSITORY SCAN")
        print("=" * 60)

        try:

            repository_files = (
                self.repository_scanner.scan_repository(
                    self.repository_root
                )
            )

            print(
                "Repository files discovered: "
                f"{len(repository_files)}"
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "repository_scan",
                "reason": str(error),
            }

        # ========================================================
        # 2. Retrieve relevant code
        # ========================================================

        print("\n" + "=" * 60)
        print("CODE RETRIEVAL")
        print("=" * 60)

        try:

            search_results = (
                self.retriever.search(
                    query=request,
                    top_k=5,
                )
            )

            print(
                "Relevant code chunks: "
                f"{len(search_results)}"
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "retrieval",
                "reason": str(error),
            }

        # ========================================================
        # 3. Determine request type
        # ========================================================

        request_type = self._classify_request(
            request
        )

        print("\n" + "=" * 60)
        print(
            f"REQUEST MODE: {request_type.upper()}"
        )
        print("=" * 60)

        # ========================================================
        # 4. Question mode
        # ========================================================

        if request_type == "question":

            return self._answer_question(
                request=request,
                search_results=search_results,
            )

        # ========================================================
        # 5. Modification mode
        # ========================================================

        return self._modify_repository(
            request=request,
            search_results=search_results,
        )

    # ============================================================
    # Question Mode
    # ============================================================

    def _answer_question(
        self,
        request: str,
        search_results: list[dict],
    ) -> dict:

        print("\nRetrieving relevant code...")

        context = self._build_context(
            search_results
        )

        prompt = f"""
You are Coding Hermes, an AI software engineering agent.

The user is asking a question about a repository.

User question:

{request}

Repository context:

{context}

Answer the user's question using ONLY the
repository context provided above.

Do not invent files, functions, variables,
or behavior that is not present in the context.

When possible, mention:
- file name
- function/class name
- relevant line numbers
- what the code does

Return a concise, technically accurate answer.
""".strip()

        try:

            answer = self.llm_service.generate(
                prompt=prompt
            )

            return {
                "success": True,
                "stage": "question",
                "answer": answer,
                "search_results": search_results,
            }

        except Exception as error:

            return {
                "success": False,
                "stage": "question",
                "reason": str(error),
                "search_results": search_results,
            }

    # ============================================================
    # Modification Mode
    # ============================================================

    def _modify_repository(
        self,
        request: str,
        search_results: list[dict],
    ) -> dict:

        context = self._build_context(
            search_results
        )

        # ========================================================
        # Generate initial code change
        # ========================================================

        print("\n" + "=" * 60)
        print("GENERATE CODE CHANGE")
        print("=" * 60)

        change_prompt = f"""
You are Coding Hermes, an AI software engineering agent.

User request:

{request}

Relevant repository context:

{context}

Determine the smallest implementation change
required to satisfy the user's request.

Important rules:

1. Modify implementation code when appropriate.
2. Do NOT modify tests unless the user explicitly
   asks to modify tests.
3. Do NOT modify unrelated files.
4. Do NOT invent APIs or URLs.
5. Use the exact file path and code from the
   repository context.
6. Return ONLY valid JSON.
7. Do not use markdown.
8. Do not include explanations outside the JSON.

Required JSON format:

{{
    "file_path": "path/to/file.py",
    "old_code": "exact existing code",
    "new_code": "replacement code",
    "explanation": "short explanation"
}}
""".strip()

        try:

            change = (
                self.code_change_service.generate_change(
                    prompt=change_prompt
                )
            )

        except Exception as error:

            return {
                "success": False,
                "stage": "code_generation",
                "reason": str(error),
            }

        # ========================================================
        # Validation retry loop
        # ========================================================

        max_validation_retries = 3

        for validation_attempt in range(
            1,
            max_validation_retries + 1,
        ):

            print("\n" + "=" * 60)
            print(
                f"CHANGE VALIDATION ATTEMPT "
                f"{validation_attempt}/"
                f"{max_validation_retries}"
            )
            print("=" * 60)

            print(
                f"\nFile: {change.file_path}"
            )

            print(
                f"\nOld code:\n{change.old_code}"
            )

            print(
                f"\nNew code:\n{change.new_code}"
            )

            # ====================================================
            # Discover relevant test
            # ====================================================

            print("\n" + "=" * 60)
            print("TEST DISCOVERY")
            print("=" * 60)

            relevant_test_command = (
                self.test_discovery_service
                .discover_best_for_file(
                    change.file_path
                )
            )

            if relevant_test_command is None:

                return {
                    "success": False,
                    "stage": "verification",
                    "verification": (
                        "no_relevant_tests_found"
                    ),
                    "warning": (
                        "The requested change was generated "
                        "but Coding Hermes could not find "
                        "a test relevant to the changed file."
                    ),
                    "change": change,
                }

            print(
                "\nRelevant test command:"
            )

            print(
                " ".join(relevant_test_command)
            )

            # ====================================================
            # Apply change
            # ====================================================

            print("\n" + "=" * 60)
            print("APPLY CHANGE")
            print("=" * 60)

            try:

                result = (
                    self.modification_service.apply_change(
                        change=change,
                        test_command=(
                            relevant_test_command
                        ),
                    )
                )

            except Exception as error:

                return {
                    "success": False,
                    "stage": "modification",
                    "reason": str(error),
                    "change": change,
                    "test_command": (
                        relevant_test_command
                    ),
                }

            # ====================================================
            # Change succeeded
            # ====================================================

            if result.get("success"):

                print(
                    "\nChange verified successfully."
                )

                return {
                    "success": True,
                    "stage": "completed",
                    "change": change,
                    "test_command": (
                        relevant_test_command
                    ),
                    "attempts": validation_attempt,
                    "verification": "passed",
                    "result": result,
                }

            # ====================================================
            # Validation failure
            # ====================================================

            if result.get("stage") == "validation":

                print(
                    "\nGenerated change was rejected "
                    "during validation."
                )

                print(
                    "The file was NOT modified."
                )

                # ------------------------------------------------
                # Maximum validation retries
                # ------------------------------------------------

                if (
                    validation_attempt
                    >= max_validation_retries
                ):

                    return {
                        "success": False,
                        "stage": "validation_failed",
                        "change": change,
                        "test_command": (
                            relevant_test_command
                        ),
                        "attempts": validation_attempt,
                        "reason": (
                            "Maximum validation retries "
                            "reached."
                        ),
                        "result": result,
                    }

                # ------------------------------------------------
                # Read actual current file
                # ------------------------------------------------

                try:

                    target_file = (
                        self.repository_root
                        / change.file_path
                    ).resolve()

                    if not target_file.is_relative_to(
                        self.repository_root
                    ):
                        raise ValueError(
                            "Generated file path is "
                            "outside the repository."
                        )

                    if not target_file.exists():

                        raise FileNotFoundError(
                            f"File does not exist: "
                            f"{change.file_path}"
                        )

                    if not target_file.is_file():

                        raise ValueError(
                            f"Target is not a file: "
                            f"{change.file_path}"
                        )

                    current_file_content = (
                        target_file.read_text(
                            encoding="utf-8"
                        )
                    )

                except Exception as error:

                    return {
                        "success": False,
                        "stage": "validation_retry",
                        "change": change,
                        "reason": (
                            "Could not read the current "
                            f"target file: {error}"
                        ),
                    }

                # ------------------------------------------------
                # Generate corrected change
                # ------------------------------------------------

                print(
                    "\nGenerating corrected change "
                    "from the actual file..."
                )

                retry_prompt = f"""
The previous code change generated by the model
was rejected because its old_code did not exist
in the actual file.

You must generate a corrected change.

============================================================
ORIGINAL USER REQUEST
============================================================

{request}

============================================================
TARGET FILE
============================================================

{change.file_path}

============================================================
ACTUAL CURRENT FILE CONTENT
============================================================

{current_file_content}

============================================================
PREVIOUS INVALID CHANGE
============================================================

Old code:

{change.old_code}

New code:

{change.new_code}

Reason it was rejected:

{result.get("reason")}

============================================================
STRICT REQUIREMENTS
============================================================

1. The ACTUAL CURRENT FILE CONTENT above is the
   source of truth.

2. old_code MUST be copied exactly from the
   current file.

3. old_code MUST be an exact contiguous substring
   of the current file.

4. Do NOT use old_code from the previous change
   unless it actually exists in the current file.

5. Prefer the smallest possible change.

6. If only one line needs changing, use only
   that line as old_code.

7. Do NOT modify tests.

8. Do NOT modify assert statements.

9. Do NOT modify unrelated code.

10. Do NOT invent files or APIs.

11. new_code must contain only the replacement.

12. Return ONLY valid JSON.

Required format:

{{
    "file_path": "{change.file_path}",
    "old_code": "exact code from current file",
    "new_code": "replacement code",
    "explanation": "short explanation"
}}

Return ONLY the JSON object.
""".strip()

                try:

                    change = (
                        self.code_change_service
                        .generate_change(
                            prompt=retry_prompt,
                            file_path=(
                                change.file_path
                            ),
                            file_content=(
                                current_file_content
                            ),
                        )
                    )

                    continue

                except Exception as error:

                    return {
                        "success": False,
                        "stage": "validation_retry",
                        "reason": str(error),
                    }

            # ====================================================
            # Test failure
            # ====================================================

            print(
                "\nInitial change failed."
            )

            print(
                "Starting repair loop..."
            )

            try:

                repair_result = (
                    self.repair_service.repair(
                        original_request=request,
                        initial_change=change,
                        test_command=(
                            relevant_test_command
                        ),
                    )
                )

            except Exception as error:

                return {
                    "success": False,
                    "stage": "repair_failed",
                    "reason": str(error),
                    "change": change,
                    "test_command": (
                        relevant_test_command
                    ),
                }

            # ====================================================
            # Repair succeeded
            # ====================================================

            if repair_result.get("success"):

                attempts = len(
                    repair_result.get(
                        "attempts",
                        [],
                    )
                )

                return {
                    "success": True,
                    "stage": "repaired",
                    "change": (
                        repair_result.get(
                            "final_change"
                        )
                    ),
                    "test_command": (
                        relevant_test_command
                    ),
                    "attempts": attempts,
                    "verification": (
                        "passed_after_repair"
                    ),
                    "result": repair_result,
                }

            # ====================================================
            # Repair failed
            # ====================================================

            return {
                "success": False,
                "stage": "repair_failed",
                "change": change,
                "test_command": (
                    relevant_test_command
                ),
                "attempts": len(
                    repair_result.get(
                        "attempts",
                        [],
                    )
                ),
                "reason": repair_result.get(
                    "reason",
                    "Repair failed.",
                ),
                "result": repair_result,
            }

        # ========================================================
        # Should never reach here
        # ========================================================

        return {
            "success": False,
            "stage": "validation_failed",
            "reason": (
                "Validation loop ended unexpectedly."
            ),
        }

    # ============================================================
    # Request Classification
    # ============================================================

    def _classify_request(
        self,
        request: str,
    ) -> str:

        text = request.lower().strip()

        question_patterns = [
            "where",
            "what",
            "which",
            "who",
            "how does",
            "how is",
            "explain",
            "show me",
            "find",
            "locate",
            "tell me",
        ]

        modification_patterns = [
            "change",
            "modify",
            "update",
            "fix",
            "add",
            "remove",
            "delete",
            "replace",
            "rename",
            "refactor",
            "implement",
            "make",
            "convert",
            "improve",
        ]

        # Modification patterns take priority.
        # This prevents requests such as
        # "change X" from accidentally becoming
        # question requests.

        for pattern in modification_patterns:

            if pattern in text:

                return "modification"

        for pattern in question_patterns:

            if pattern in text:

                return "question"

        # Coding Hermes is primarily a coding agent,
        # so unknown requests default to modification.

        return "modification"

    # ============================================================
    # Build Repository Context
    # ============================================================

    def _build_context(
        self,
        search_results: list[dict],
    ) -> str:

        context_parts = []

        for result in search_results:

            chunk = result.get("chunk")

            if chunk is None:
                continue

            # CodeChunk is a Pydantic model,
            # so access its attributes directly.

            file_path = chunk.file_path
            symbol_type = chunk.symbol_type
            symbol_name = chunk.symbol_name
            start_line = chunk.start_line
            end_line = chunk.end_line
            content = chunk.content

            context_parts.append(
                (
                    f"File: {file_path}\n"
                    f"Symbol: {symbol_name}\n"
                    f"Type: {symbol_type}\n"
                    f"Lines: {start_line}-{end_line}\n"
                    f"Code:\n{content}"
                )
            )

        if not context_parts:

            return (
                "No relevant repository code "
                "was retrieved."
            )

        return "\n\n".join(
            context_parts
        )