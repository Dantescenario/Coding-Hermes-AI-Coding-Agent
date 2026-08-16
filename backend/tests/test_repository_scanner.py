from pathlib import Path

from app.services.repository_scanner import RepositoryScanner


scanner = RepositoryScanner()

repository_path = Path(
    r"D:\coding_hermes\repositories\rag-based-ai"
)

files = scanner.scan_repository(repository_path)

for file in files:
    print(file)