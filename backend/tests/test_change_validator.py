from pathlib import Path

from app.models.code_change import CodeChange
from app.services.change_validator import ChangeValidator


repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

validator = ChangeValidator(
    repository_root=repository_root
)


# --------------------------------
# Test invalid change
# --------------------------------

bad_change = CodeChange(
    file_path="process_incoming.py",
    old_code="inference_function",
    new_code="# Generate a response using the LLM.",
    explanation="Add comment before inference function",
)


result = validator.validate(
    bad_change
)


print("=" * 60)
print("INVALID CHANGE TEST")
print("=" * 60)

print("Valid:", result["valid"])
print("Reason:", result["reason"])


# --------------------------------
# Test valid change
# --------------------------------

good_change = CodeChange(
    file_path="process_incoming.py",
    old_code="def inference(prompt):",
    new_code=(
        "# Generate a response using the LLM.\n"
        "def inference(prompt):"
    ),
    explanation="Add comment before inference function",
)


result = validator.validate(
    good_change
)


print("\n" + "=" * 60)
print("VALID CHANGE TEST")
print("=" * 60)

print("Valid:", result["valid"])
print("Reason:", result["reason"])