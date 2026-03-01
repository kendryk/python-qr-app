from pathlib import Path
import qrcode
from app.utils.os_utils import open_file


class QrService:
    def __init__(self, output_dir: Path, filename: str = "qrcode.png"):
        self.output_dir = output_dir
        self.filename = filename
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, data: str) -> Path:
        img = qrcode.make(data)
        output_path = self.output_dir / self.filename
        img.save(output_path)
        return output_path

    def open_generated(self, path: Path) -> None:
        open_file(str(path))
