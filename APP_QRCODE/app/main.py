import tkinter as tk
from pathlib import Path

from app.ui import AppUI
from app.services.history_service import HistoryService
from app.services.qr_service import QrService
from app.utils.os_utils import project_root


def main():
    root_dir = project_root()
    history = HistoryService(root_dir / "data" / "urls.json")
    qr = QrService(root_dir / "output", filename="qrcode.png")

    root = tk.Tk()
    AppUI(root, history, qr)
    root.mainloop()


if __name__ == "__main__":
    main()
