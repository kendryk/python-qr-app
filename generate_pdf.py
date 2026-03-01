import tkinter as tk
from tkinter import messagebox
import requests
import os
import sys
import subprocess


def ouvrir_pdf(chemin):
    if sys.platform.startswith("win"):
        os.startfile(chemin)
    elif sys.platform.startswith("darwin"):
        subprocess.call(["open", chemin])
    else:
        subprocess.call(["xdg-open", chemin])


def telecharger_depuis_url():
    url = entry_url.get().strip()

    if not url:
        messagebox.showerror("Erreur", "Veuillez saisir une adresse URL")
        return

    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()

        fichier = "document.pdf"
        with open(fichier, "wb") as f:
            for chunk in response.iter_content(8192):
                f.write(chunk)

        ouvrir_pdf(fichier)

    except Exception as e:
        messagebox.showerror("Erreur", str(e))


# ----- Fenêtre -----
root = tk.Tk()
root.title("Télécharger un PDF")
root.geometry("500x150")

tk.Label(root, text="Adresse du PDF :").pack(pady=5)

entry_url = tk.Entry(root, width=60)
entry_url.pack(pady=5)

tk.Button(
    root,
    text="Télécharger et ouvrir",
    command=telecharger_depuis_url
).pack(pady=10)

root.mainloop()
