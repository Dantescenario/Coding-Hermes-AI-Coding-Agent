from app.services.request_classifier import (
    RequestClassifier,
    RequestType,
)


classifier = RequestClassifier()


tests = {
    "Find where the model generates a response.": (
        RequestType.QUESTION
    ),
    "Where is the inference function?": (
        RequestType.QUESTION
    ),
    "Explain how embeddings are generated.": (
        RequestType.QUESTION
    ),
    "Fix the add function.": (
        RequestType.MODIFICATION
    ),
    "Change add to perform multiplication.": (
        RequestType.MODIFICATION
    ),
    "Add logging to the API.": (
        RequestType.MODIFICATION
    ),
    "Remove the unused function.": (
        RequestType.MODIFICATION
    ),
}


for request, expected in tests.items():

    result = classifier.classify(request)

    print(
        f"Request: {request}"
    )

    print(
        f"Expected: {expected.value}"
    )

    print(
        f"Actual: {result.value}"
    )

    assert result == expected

    print("PASS")
    print("-" * 60)


print(
    "\nREQUEST CLASSIFIER TEST PASSED"
)