import tkinter as tk
from tkinter import messagebox
import qrcode
import os
import sys
import subprocess


def ouvrir_image(chemin):
    if sys.platform.startswith("win"):
        os.startfile(chemin)
    elif sys.platform.startswith("darwin"):
        subprocess.call(["open", chemin])
    else:
        subprocess.call(["xdg-open", chemin])


def generer_qr():
    data = entry_url.get().strip()

    if not data:
        messagebox.showerror("Erreur", "Veuillez saisir une adresse")
        return

    try:
        img = qrcode.make(data)
        fichier = "qrcode.png"
        img.save(fichier)

        ouvrir_image(fichier)

        messagebox.showinfo("Succès", "QR Code généré avec succès")

    except Exception as e:
        messagebox.showerror("Erreur", str(e))


# ----- Fenêtre -----
root = tk.Tk()
root.title("Générateur de QR Code")
root.geometry("550x160")

tk.Label(root, text="Adresse à encoder dans le QR Code :").pack(pady=5)

entry_url = tk.Entry(root, width=70)
entry_url.pack(pady=5)

tk.Button(
    root,
    text="Générer le QR Code",
    command=generer_qr
).pack(pady=10)

root.mainloop()
