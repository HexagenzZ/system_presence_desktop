import tkinter as tk
from view.styles import (
    BG_COLOR, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, ACCENT_COLOR, BORDER_COLOR,
    FONT_SUBTITLE, FONT_HEADER, FONT_BODY, create_card
)

class BiodataView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_COLOR)
        self.user = user
        self.init_ui()

    def init_ui(self):
        # Configure layout to center the profile panel
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)

        card = create_card(self)
        card.grid(row=1, column=1, padx=20, pady=20, ipadx=40, ipady=30)

        # Title
        title_label = tk.Label(
            card,
            text="PROFIL PENGGUNA",
            font=FONT_SUBTITLE,
            bg=CARD_BG,
            fg=ACCENT_COLOR
        )
        title_label.pack(pady=(0, 20))

        # Photo/Avatar placeholder using user's initial
        avatar_canvas = tk.Canvas(
            card,
            width=100,
            height=100,
            bg=BG_COLOR,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            bd=0
        )
        avatar_canvas.create_oval(15, 15, 85, 85, fill=BORDER_COLOR, outline="")
        
        initial = self.user.full_name[0].upper() if self.user.full_name else "?"
        avatar_canvas.create_text(50, 50, text=initial, fill=TEXT_PRIMARY, font=("Helvetica", 28, "bold"))
        avatar_canvas.pack(pady=(0, 20))

        # User details grid
        grid_frame = tk.Frame(card, bg=CARD_BG)
        grid_frame.pack(fill="x", pady=10)

        role_display = "Dosen" if self.user.role == "dosen" else "Mahasiswa" if self.user.role == "mahasiswa" else "Administrator"
        nim_nip_label = "NIP" if self.user.role == "dosen" else "NIM" if self.user.role == "mahasiswa" else "NIP/NIM"
        
        date_str = self.user.created_at.strftime("%d %b %Y, %H:%M:%S") if self.user.created_at else "-"

        biodata_entries = [
            ("Nama Lengkap", self.user.full_name),
            ("Username", self.user.username),
            ("Peran / Role", role_display),
            (f"Nomor Induk ({nim_nip_label})", self.user.nim_nip),
            ("Email", self.user.email),
            ("Tanggal Terdaftar", date_str),
        ]

        for i, (label, val) in enumerate(biodata_entries):
            # Label
            lbl = tk.Label(
                grid_frame,
                text=label,
                font=FONT_HEADER,
                bg=CARD_BG,
                fg=TEXT_SECONDARY,
                anchor="e",
                width=18
            )
            lbl.grid(row=i, column=0, padx=(0, 15), pady=8, sticky="ne")

            # Value
            value_lbl = tk.Label(
                grid_frame,
                text=val,
                font=FONT_BODY,
                bg=CARD_BG,
                fg=TEXT_PRIMARY,
                anchor="w",
                justify="left",
                wraplength=350
            )
            value_lbl.grid(row=i, column=1, pady=8, sticky="nw")
