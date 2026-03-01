import json
from pathlib import Path
from typing import List


class HistoryService:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> List[str]:
        if not self.file_path.exists():
            return []
        try:
            data = json.loads(self.file_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return [x.strip() for x in data if isinstance(x, str) and x.strip()]
        except Exception:
            pass
        return []

    def save(self, urls: List[str]) -> None:
        self.file_path.write_text(
            json.dumps(urls, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, url: str) -> List[str]:
        url = url.strip()
        urls = self.load()
        if url in urls:
            urls.remove(url)
        urls.insert(0, url)
        self.save(urls)
        return urls

    def delete(self, url: str) -> List[str]:
        urls = self.load()
        if url in urls:
            urls.remove(url)
            self.save(urls)
        return urls

    def clear(self) -> List[str]:
        self.save([])
        return []
