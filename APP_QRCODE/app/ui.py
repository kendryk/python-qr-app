import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional
from urllib.parse import urlparse

from PIL import Image, ImageTk
from app.services.history_service import HistoryService
from app.services.qr_service import QrService


class AppUI:
    def __init__(self, root: tk.Tk, history: HistoryService, qr: QrService):
        self.root = root
        self.history = history
        self.qr = qr

        self.root.title("Générateur de QR Code")
        self.root.geometry("900x520")
        self.root.minsize(860,480)
        
        # charge l'icone 
        icon = ImageTk.PhotoImage(Image.open("assets/icon.png"))
        self.root.iconphoto(True, icon)
        self.root.mainloop()

        self.entry_url: Optional[tk.Entry] = None
        self.tree: Optional[ttk.Treeview]= None

        # Aperçu QR
        self.preview_label: Optional[ttk.Label] = None
        self._preview_imgtk: Optional[ImageTk.PhotoImage] = None  # garder une référence
        self._last_output_path = None

        # Barre de statut
        self.status_var = tk.StringVar(value="Prêt")

        self._setup_style()
        self._build()
        self.refresh_table(self.history.load())

    # ---------------- Style ----------------
    def _setup_style(self):
        style = ttk.Style()
        # Utilise un thème plus moderne si dispo
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TButton", padding=(10, 6))
        style.configure("TLabel", padding=(0, 2))
        style.configure("TLabelframe", padding=(10, 8))
        style.configure("Treeview", rowheight=26)

     # ---------------- UI ----------------
    def _build(self):
        # Layout global : haut = input, milieu = tableau + preview, bas = actions + statut
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)

        # ---------- Bloc saisie ----------
        frm_input = ttk.Labelframe(container, text="Entrée")
        frm_input.pack(fill="x")

        frm_input.columnconfigure(0, weight=1)

        ttk.Label(frm_input, text="Adresse (URL) à encoder :").grid(row=0, column=0, sticky="w")

        self.entry_url = ttk.Entry(frm_input)
        self.entry_url.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        self.entry_url.insert(0, "https://")
        self.entry_url.bind("<Return>", lambda e: self.on_generate())

        btn_generate = ttk.Button(frm_input, text="Générer", command=self.on_generate)
        btn_generate.grid(row=1, column=1, padx=(10, 0), pady=(6, 0))

        # ---------- Zone principale (table + preview) ----------
        frm_main = ttk.Frame(container)
        frm_main.pack(fill="both", expand=True, pady=12)

        frm_main.columnconfigure(0, weight=3)
        frm_main.columnconfigure(1, weight=2)
        frm_main.rowconfigure(0, weight=1)

        # ---- Historique (table) ----
        frm_history = ttk.Labelframe(frm_main, text="Historique")
        frm_history.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        frm_history.columnconfigure(0, weight=1)
        frm_history.rowconfigure(0, weight=1)

        columns = ("#", "url")
        self.tree = ttk.Treeview(frm_history, columns=columns, show="headings", height=12)
        self.tree.heading("#", text="#")
        self.tree.heading("url", text="URL")

        self.tree.column("#", width=50, anchor="center", stretch=False)
        self.tree.column("url", anchor="w", stretch=True)

        yscroll = ttk.Scrollbar(frm_history, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")

        # Ajustement largeur au resize + au premier affichage (seulement ça)
        frm_history.bind("<Configure>", self._on_history_resize)
        self.root.after(50, self._fit_tree_columns)

        # Double-clic : réutiliser
        self.tree.bind("<Double-1>", lambda e: self.on_reuse())

        # ---- Aperçu QR ----
        frm_preview = ttk.Labelframe(frm_main, text="Aperçu")
        frm_preview.grid(row=0, column=1, sticky="nsew")
        frm_preview.columnconfigure(0, weight=1)
        frm_preview.rowconfigure(0, weight=1)

        self.preview_label = ttk.Label(frm_preview, text="Aucun QR généré", anchor="center")
        self.preview_label.grid(row=0, column=0, sticky="nsew")

        frm_preview_actions = ttk.Frame(frm_preview)
        frm_preview_actions.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        frm_preview_actions.columnconfigure(0, weight=1)

        ttk.Button(frm_preview_actions, text="Ouvrir l'image", command=self.on_open_image).pack(side="left")
        ttk.Button(frm_preview_actions, text="Copier l'URL sélectionnée", command=self.on_copy).pack(side="right")

        # ---------- Actions ----------
        frm_actions = ttk.Frame(container)
        frm_actions.pack(fill="x")

        ttk.Button(frm_actions, text="↩️ Réutiliser", command=self.on_reuse).pack(side="left")
        ttk.Button(frm_actions, text="🗑️ Supprimer", command=self.on_delete).pack(side="left", padx=(8, 0))
        ttk.Button(frm_actions, text="🧹 Vider tout", command=self.on_clear).pack(side="right")

        # ---------- Barre de statut ----------
        status = ttk.Label(container, textvariable=self.status_var, anchor="w")
        status.pack(fill="x", pady=(10, 0))

    # ---------------- Ajuste ----------------
    def _on_history_resize(self, event):
        # event.width = largeur du frame history, plus fiable que Treeview au démarrage
        self._fit_tree_columns(event.width)

    def _fit_tree_columns(self, container_width: int | None = None):
        if not self.tree:
            return

        # Largeur dispo : soit celle fournie, soit celle calculée
        if container_width is None:
            container_width = self.tree.winfo_width()

        fixed_col = 50  # "#"
        scrollbar_pad = 30  # marge pour scrollbar + bordures
        new_url_width = max(150, container_width - fixed_col - scrollbar_pad)

        self.tree.column("#", width=fixed_col, stretch=False)
        self.tree.column("url", width=new_url_width, stretch=True)

    # ---------------- Helpers ----------------
    def set_status(self, text: str):
        self.status_var.set(text)

    def get_selected_url(self) -> Optional[str]:
        if not self.tree:
            return None
        sel = self.tree.selection()
        if not sel:
            return None
        item_id = sel[0]
        return self.tree.item(item_id, "values")[1]

    def refresh_table(self, urls: List[str]):
        if not self.tree:
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, url in enumerate(urls, start=1):
            self.tree.insert("", "end", values=(i, url))

    def is_valid_url(self, url: str) -> bool:
        # Validation simple et utile
        if url in ("https://", "http://"):
            return False
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        if not parsed.netloc:
            return False
        return True

    def update_preview(self, image_path: str):
        # Charge et redimensionne pour l'aperçu
        try:
            img = Image.open(image_path)
            img = img.convert("RGBA")
            img.thumbnail((320, 320))
            self._preview_imgtk = ImageTk.PhotoImage(img)
            if self.preview_label:
                self.preview_label.configure(image=self._preview_imgtk, text="")
            self.set_status("QR généré et affiché.")
        except Exception as e:
            self.set_status(f"Aperçu impossible : {e}")

    # ---------------- Actions ----------------
    def on_generate(self):
        if not self.entry_url:
            return

        data = self.entry_url.get().strip()

        if not data:
            messagebox.showerror("Erreur", "Veuillez saisir une adresse.")
            return

        if not self.is_valid_url(data):
            messagebox.showerror(
                "URL invalide",
                "Saisis une URL complète et valide, ex: https://exemple.com"
            )
            return

        try:
            output_path = self.qr.generate(data)
            self._last_output_path = str(output_path)

            urls = self.history.add(data)
            self.refresh_table(urls)

            # Aperçu dans la fenêtre (au lieu d'ouvrir le fichier)
            self.update_preview(self._last_output_path)

        except Exception as e:
            messagebox.showerror("Erreur", str(e))
            self.set_status("Erreur lors de la génération.")

    def on_open_image(self):
        if not self._last_output_path:
            self.set_status("Aucun fichier à ouvrir.")
            return
        try:
            self.qr.open_generated(self._last_output_path)
            self.set_status("Image ouverte.")
        except Exception as e:
            self.set_status(f"Ouverture impossible : {e}")

    def on_copy(self):
        url = self.get_selected_url()
        if not url:
            self.set_status("Sélectionne une ligne d'abord.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(url)
        self.root.update()
        self.set_status("URL copiée ✅")

    def on_reuse(self):
        if not self.entry_url:
            return
        url = self.get_selected_url()
        if not url:
            self.set_status("Sélectionne une ligne d'abord.")
            return

        self.entry_url.delete(0, tk.END)
        self.entry_url.insert(0, url)
        self.set_status("URL remise dans le champ.")

    def on_delete(self):
        url = self.get_selected_url()
        if not url:
            self.set_status("Sélectionne une ligne d'abord.")
            return

        urls = self.history.delete(url)
        self.refresh_table(urls)
        self.set_status("Entrée supprimée.")

    def on_clear(self):
        urls = self.history.clear()
        self.refresh_table(urls)
        self.set_status("Historique vidé.")