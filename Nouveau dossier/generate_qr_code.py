import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import qrcode
import os
import sys
import subprocess
import json

FICHIER_DATA = "urls.json"
MAX_URLS = 5


def ouvrir_image(chemin):
    if sys.platform.startswith("win"):
        os.startfile(chemin)
    elif sys.platform.startswith("darwin"):
        subprocess.call(["open", chemin])
    else:
        subprocess.call(["xdg-open", chemin])


# ---------- Persistance ----------
def charger_urls():
    if not os.path.exists(FICHIER_DATA):
        return []
    try:
        with open(FICHIER_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            # on garde uniquement des strings non vides
            return [x for x in data if isinstance(x, str) and x.strip()]
    except Exception:
        pass
    return []


def sauvegarder_urls(urls):
    urls = urls[:MAX_URLS]
    with open(FICHIER_DATA, "w", encoding="utf-8") as f:
        json.dump(urls, f, ensure_ascii=False, indent=2)


def ajouter_url(url):
    urls = charger_urls()
    url = url.strip()
    if url in urls:
        urls.remove(url)
    urls.insert(0, url)
    sauvegarder_urls(urls)
    rafraichir_table()


def supprimer_url_selection():
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Info", "Sélectionne une ligne d'abord.")
        return

    item_id = sel[0]
    url = tree.item(item_id, "values")[1]

    urls = charger_urls()
    if url in urls:
        urls.remove(url)
        sauvegarder_urls(urls)

    rafraichir_table()


def copier_url_selection():
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Info", "Sélectionne une ligne d'abord.")
        return

    item_id = sel[0]
    url = tree.item(item_id, "values")[1]

    root.clipboard_clear()
    root.clipboard_append(url)
    root.update()  # pour être sûr que le presse-papiers est rempli
    messagebox.showinfo("Copié", "URL copiée dans le presse-papiers ✅")


def reutiliser_url_selection():
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Info", "Sélectionne une ligne d'abord.")
        return

    item_id = sel[0]
    url = tree.item(item_id, "values")[1]

    entry_url.delete(0, tk.END)
    entry_url.insert(0, url)


def rafraichir_table():
    for item in tree.get_children():
        tree.delete(item)

    urls = charger_urls()
    for i, url in enumerate(urls, start=1):
        tree.insert("", "end", values=(i, url))


# ---------- QR ----------
def generer_qr():
    data = entry_url.get().strip()
    if not data:
        messagebox.showerror("Erreur", "Veuillez saisir une adresse")
        return

    try:
        img = qrcode.make(data)
        fichier = "qrcode.png"
        img.save(fichier)

        ajouter_url(data)
        ouvrir_image(fichier)

    except Exception as e:
        messagebox.showerror("Erreur", str(e))


# ---------- UI ----------
root = tk.Tk()
root.title("Générateur de QR Code")
root.geometry("800x420")

frm_top = tk.Frame(root)
frm_top.pack(fill="x", padx=10, pady=10)

tk.Label(frm_top, text="Adresse à encoder :").pack(anchor="w")

entry_url = tk.Entry(frm_top, width=110)
entry_url.pack(fill="x", pady=5)

tk.Button(frm_top, text="Générer le QR Code", command=generer_qr).pack(pady=5)

tk.Label(root, text="Historique (max 5) : sélectionne une ligne puis utilise les boutons").pack(anchor="w", padx=10)

# Table
columns = ("#","url")
tree = ttk.Treeview(root, columns=columns, show="headings", height=8)
tree.heading("#", text="#")
tree.heading("url", text="URL")

tree.column("#", width=40, anchor="center", stretch=False)
tree.column("url", width=700, anchor="w")

tree.pack(fill="both", expand=True, padx=10, pady=10)

# Boutons actions
frm_btn = tk.Frame(root)
frm_btn.pack(fill="x", padx=10, pady=5)

tk.Button(frm_btn, text="📋 Copier", command=copier_url_selection).pack(side="left", padx=5)
tk.Button(frm_btn, text="↩️ Réutiliser", command=reutiliser_url_selection).pack(side="left", padx=5)
tk.Button(frm_btn, text="🗑️ Supprimer", command=supprimer_url_selection).pack(side="left", padx=5)

tk.Button(frm_btn, text="🧹 Vider tout", command=lambda: (sauvegarder_urls([]), rafraichir_table())).pack(side="right", padx=5)

rafraichir_table()
root.mainloop()
