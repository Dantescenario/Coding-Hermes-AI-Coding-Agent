import json
import re

from app.models.code_change import CodeChange
from app.services.llm_service import LLMService


class CodeChangeService:

    def __init__(
        self,
        llm_service: LLMService,
    ):
        self.llm_service = llm_service

    def generate_change(
        self,
        prompt: str,
        file_path: str | None = None,
        file_content: str | None = None,
    ) -> CodeChange:

        repository_context = ""

        if file_path is not None and file_content is not None:
            repository_context = f"""
TARGET FILE:
{file_path}

CURRENT FILE CONTENT:
{file_content}
"""

        strict_prompt = f"""
You are Coding Hermes, an AI software engineering code modification agent.

Your job is to generate a SMALL, PRECISE code change.

{repository_context}

============================================================
CRITICAL RULES
============================================================

1. The CURRENT FILE CONTENT is the source of truth.

2. You MUST NOT invent the current contents of the file.

3. old_code MUST be copied EXACTLY from the CURRENT FILE CONTENT.

4. old_code MUST be a contiguous substring of the CURRENT FILE CONTENT.

5. Preserve indentation and whitespace exactly.

6. If only one line needs to change, old_code should normally
   contain only that one line.

7. new_code must contain ONLY the replacement code.

8. Do NOT return the entire file as old_code.

9. Do NOT return the entire file as new_code.

10. Do NOT modify tests unless the user explicitly asks
    you to modify tests.

11. Do NOT modify assert statements.

12. Do NOT change expected test values.

13. Do NOT modify unrelated code.

14. Do NOT invent files.

15. Do NOT invent functions.

16. Do NOT invent APIs.

17. Make the smallest possible implementation change.

18. Return ONLY valid JSON.

19. Do NOT use Markdown.

20. Do NOT use code fences.

21. Do NOT put explanatory text before or after the JSON.

============================================================
EXAMPLE
============================================================

CURRENT FILE CONTENT:

def add(a, b):
    return a - b


result = add(2, 3)

assert result == 5

USER REQUEST:

Change the add function so that it performs addition.

CORRECT RESPONSE:

{{
    "file_path": "hermes_test.py",
    "old_code": "return a - b",
    "new_code": "return a + b",
    "explanation": "Changed subtraction to addition."
}}

INCORRECT RESPONSE:

{{
    "file_path": "hermes_test.py",
    "old_code": "def add(a, b):\\n    return a - b\\n\\n\\nresult = add(2, 3)\\n\\nassert result == 5",
    "new_code": "def add(a, b):\\n    return a + b\\n\\n\\nresult = add(2, 3)\\n\\nassert result == 5",
    "explanation": "Changed the function."
}}

============================================================
USER REQUEST
============================================================

{prompt}

============================================================
OUTPUT FORMAT
============================================================

Return ONLY this JSON structure:

{{
    "file_path": "exact/file/path.py",
    "old_code": "exact existing substring",
    "new_code": "replacement code",
    "explanation": "short explanation"
}}
""".strip()

        response = self.llm_service.generate(
            prompt=strict_prompt
        )

        response = self._clean_response(response)

        # --------------------------------------------------
        # Parse JSON
        # --------------------------------------------------

        try:
            data = json.loads(response)

        except json.JSONDecodeError as error:

            raise ValueError(
                "LLM returned invalid JSON.\n\n"
                f"Response:\n{response}"
            ) from error

        # --------------------------------------------------
        # Validate response structure
        # --------------------------------------------------

        required_fields = {
            "file_path",
            "old_code",
            "new_code",
            "explanation",
        }

        missing_fields = (
            required_fields - data.keys()
        )

        if missing_fields:

            raise ValueError(
                "LLM JSON is missing required fields: "
                f"{sorted(missing_fields)}"
            )

        # --------------------------------------------------
        # Validate basic values
        # --------------------------------------------------

        if not isinstance(data["file_path"], str):
            raise ValueError(
                "file_path must be a string."
            )

        if not isinstance(data["old_code"], str):
            raise ValueError(
                "old_code must be a string."
            )

        if not isinstance(data["new_code"], str):
            raise ValueError(
                "new_code must be a string."
            )

        if not data["old_code"]:
            raise ValueError(
                "LLM returned an empty old_code."
            )

        if not data["new_code"]:
            raise ValueError(
                "LLM returned an empty new_code."
            )

        # --------------------------------------------------
        # Verify target file when file content is available
        # --------------------------------------------------

        if file_content is not None:

            if data["old_code"] not in file_content:

                raise ValueError(
                    "LLM generated old_code that does not "
                    "exist in the current file.\n\n"
                    f"File: {file_path}\n\n"
                    f"Generated old_code:\n"
                    f"{repr(data['old_code'])}\n\n"
                    f"Current file:\n"
                    f"{repr(file_content)}"
                )

        # --------------------------------------------------
        # Prevent accidental whole-file replacement
        # --------------------------------------------------

        if (
            file_content is not None
            and len(data["old_code"]) >= len(file_content)
        ):

            raise ValueError(
                "LLM attempted to replace the entire file. "
                "Coding Hermes requires a minimal code change."
            )

        # --------------------------------------------------
        # Validate file path
        # --------------------------------------------------

        if (
            file_path is not None
            and data["file_path"] != file_path
        ):

            raise ValueError(
                "LLM returned an unexpected file path.\n"
                f"Expected: {file_path}\n"
                f"Received: {data['file_path']}"
            )

        # --------------------------------------------------
        # Convert to CodeChange model
        # --------------------------------------------------

        return CodeChange.model_validate(data)

    # ============================================================
    # Clean LLM response
    # ============================================================

    @staticmethod
    def _clean_response(
        response: str,
    ) -> str:

        if not isinstance(response, str):
            raise ValueError(
                "LLM response must be a string."
            )

        response = response.strip()

        # --------------------------------------------------
        # Remove markdown fences
        # --------------------------------------------------

        response = re.sub(
            r"^```json\s*",
            "",
            response,
            flags=re.IGNORECASE,
        )

        response = re.sub(
            r"^```\s*",
            "",
            response,
        )

        response = re.sub(
            r"\s*```$",
            "",
            response,
        )

        response = response.strip()

        # --------------------------------------------------
        # Extract JSON object if model added extra text
        # --------------------------------------------------

        first_brace = response.find("{")
        last_brace = response.rfind("}")

        if (
            first_brace != -1
            and last_brace != -1
            and last_brace > first_brace
        ):

            response = response[
                first_brace:last_brace + 1
            ]

        return response.strip()