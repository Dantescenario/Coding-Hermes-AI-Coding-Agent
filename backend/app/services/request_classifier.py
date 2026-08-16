from enum import Enum


class RequestType(str, Enum):
    QUESTION = "question"
    MODIFICATION = "modification"


class RequestClassifier:

    MODIFICATION_KEYWORDS = {
        "fix",
        "change",
        "modify",
        "update",
        "add",
        "remove",
        "delete",
        "replace",
        "refactor",
        "implement",
        "create",
        "rename",
        "rewrite",
        "correct",
        "improve",
        "optimize",
        "debug",
    }

    QUESTION_PREFIXES = (
        "where",
        "what",
        "why",
        "how",
        "which",
        "who",
        "when",
        "can you explain",
        "explain",
        "show me",
        "find where",
        "find the",
    )

    def classify(self, request: str) -> RequestType:

        if not request or not request.strip():
            raise ValueError(
                "Request cannot be empty."
            )

        normalized = request.strip().lower()

        # Explicit modification language gets priority.
        words = set(
            normalized.replace(
                ",",
                " ",
            ).replace(
                ".",
                " ",
            ).split()
        )

        if words.intersection(
            self.MODIFICATION_KEYWORDS
        ):
            return RequestType.MODIFICATION

        # Natural-language questions.
        if normalized.endswith("?"):
            return RequestType.QUESTION

        if normalized.startswith(
            self.QUESTION_PREFIXES
        ):
            return RequestType.QUESTION

        # Default to question mode.
        #
        # This is safer than modifying code when
        # the user's intent is ambiguous.
        return RequestType.QUESTION