import os
import sys
import subprocess
from pathlib import Path


def project_root() -> Path:
    # .../APP_QRCODE/app/utils/os_utils.py -> remonte jusqu'à APP_QRCODE
    return Path(__file__).resolve().parents[2]


def open_file(path: str) -> None:
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform.startswith("darwin"):
        subprocess.call(["open", path])
    else:
        subprocess.call(["xdg-open", path])
