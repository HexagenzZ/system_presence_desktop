import tkinter as tk
from tkinter import messagebox
from view.styles import (
    BG_COLOR, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY,
    FONT_TITLE, FONT_HEADER, FONT_BODY, create_card, create_flat_button, create_input_entry
)
from controller.auth_controller import AuthController

class LoginView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_COLOR)
        self.parent = parent
        self.init_ui()

    def init_ui(self):
        # Configure layout grids to center the login container
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)

        # Center card container
        card = create_card(self)
        card.grid(row=1, column=1, padx=40, pady=40, ipadx=40, ipady=35)

        # Application Title
        title_label = tk.Label(
            card,
            text="UNIVERSITY PRESENCE",
            font=FONT_TITLE,
            bg=CARD_BG,
            fg=TEXT_PRIMARY
        )
        title_label.pack(pady=(10, 5))

        subtitle_label = tk.Label(
            card,
            text="Sistem Kehadiran Perkuliahan Multi Peran",
            font=FONT_BODY,
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        )
        subtitle_label.pack(pady=(0, 30))

        # Username / ID Input
        username_label = tk.Label(
            card,
            text="Username / NIM / NIP",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        )
        username_label.pack(fill="x", pady=(10, 2))

        self.username_entry = create_input_entry(card)
        self.username_entry.pack(fill="x", ipady=6, pady=(0, 15))

        # Password Input
        password_label = tk.Label(
            card,
            text="Password",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        )
        password_label.pack(fill="x", pady=(10, 2))

        self.password_entry = create_input_entry(card, show="*")
        self.password_entry.pack(fill="x", ipady=6, pady=(0, 10))

        # Show Password Toggle Checkbutton
        self.show_pass_var = tk.BooleanVar(value=False)
        self.show_pass_cb = tk.Checkbutton(
            card,
            text="Tampilkan Password",
            variable=self.show_pass_var,
            bg=CARD_BG,
            fg=TEXT_SECONDARY,
            selectcolor=CARD_BG,
            activebackground=CARD_BG,
            activeforeground=TEXT_PRIMARY,
            font=FONT_BODY,
            bd=0,
            command=self.toggle_password,
            cursor="hand2"
        )
        self.show_pass_cb.pack(anchor="w", pady=(0, 25))

        # Login Action Button
        self.login_btn = create_flat_button(
            card,
            text="MASUK KE APLIKASI",
            command=self.handle_login
        )
        self.login_btn.pack(fill="x", ipady=5)

    def toggle_password(self):
        """Toggles entry visibility mask when checking or unchecking the checkbutton."""
        if self.show_pass_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def handle_login(self):
        """Processes auth checking and updates window state on success."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Peringatan", "Silakan isi seluruh field")
            return

        # Perform authentication check
        user, error_msg = AuthController.authenticate(username, password)
        if user:
            self.parent.login_success(user)
        else:
            messagebox.showerror("Gagal Masuk", error_msg)
