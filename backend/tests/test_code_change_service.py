from app.services.llm_service import LLMService
from app.services.code_change_service import CodeChangeService


# --------------------------------
# Create services
# --------------------------------

llm_service = LLMService()

change_service = CodeChangeService(
    llm_service=llm_service
)


# --------------------------------
# Test prompt
# --------------------------------

prompt = """
You are a coding agent.

We need to modify a Python repository.

Return ONLY valid JSON.

Do not use markdown.
Do not use ```.

Required JSON format:

{
    "file_path": "...",
    "old_code": "...",
    "new_code": "...",
    "explanation": "..."
}

Task:

Modify process_incoming.py.

Add this comment immediately before
the inference function:

# Generate a response using the LLM.
"""


# --------------------------------
# Generate change
# --------------------------------

change = change_service.generate_change(
    prompt
)


# --------------------------------
# Display result
# --------------------------------

print("=" * 60)
print("Generated Code Change")
print("=" * 60)

print("File:")
print(change.file_path)

print("\nOld code:")
print(change.old_code)

print("\nNew code:")
print(change.new_code)

print("\nExplanation:")
print(change.explanation)