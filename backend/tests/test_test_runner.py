from pathlib import Path

from app.services.test_runner import TestRunner


# --------------------------------
# Repository
# --------------------------------

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)


# --------------------------------
# Create runner
# --------------------------------

runner = TestRunner(
    repository_root=repository_root
)


# --------------------------------
# Test 1: successful command
# --------------------------------

print("=" * 60)
print("TEST 1: Successful command")
print("=" * 60)

result = runner.run(
    ["python", "-c", "print('Coding Hermes test passed')"]
)

print("Success:", result["success"])
print("Return code:", result["return_code"])
print("Output:")
print(result["stdout"])


# --------------------------------
# Test 2: failing command
# --------------------------------

print("\n" + "=" * 60)
print("TEST 2: Failing command")
print("=" * 60)

result = runner.run(
    [
        "python",
        "-c",
        "raise Exception('Intentional test failure')"
    ]
)

print("Success:", result["success"])
print("Return code:", result["return_code"])
print("Error:")
print(result["stderr"])