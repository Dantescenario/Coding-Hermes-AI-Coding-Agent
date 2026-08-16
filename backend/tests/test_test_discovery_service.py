from pathlib import Path

from app.services.test_discovery_service import (
    TestDiscoveryService,
)


# ============================================================
# Repository
# ============================================================

repository_root = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)


# ============================================================
# Create service
# ============================================================

service = TestDiscoveryService(
    repository_root
)


# ============================================================
# Discover tests
# ============================================================

print("=" * 60)
print("TEST DISCOVERY")
print("=" * 60)


commands = service.discover()


# ============================================================
# Display discovered commands
# ============================================================

if commands:

    for command in commands:

        print(
            " ".join(command)
        )

else:

    print(
        "No test commands discovered."
    )


# ============================================================
# Discover best command
# ============================================================

print("\nBest command:")


best = service.require_test_command()


print(best)


# ============================================================
# Assertions
# ============================================================

assert best is not None

assert isinstance(
    best,
    list,
)

assert len(best) > 0


# ============================================================
# Success
# ============================================================

print(
    "\nTest discovery successful!"
)