import tkinter as tk
from tkinter import ttk, messagebox
from view.styles import (
    BG_COLOR, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, ACCENT_COLOR, ACCENT_HOVER,
    SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR, BORDER_COLOR, WHITE_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_HEADER, FONT_BODY, FONT_BODY_BOLD,
    create_card, create_flat_button, create_input_entry
)
from controller.admin_controller import AdminController
from view.biodata_view import BiodataView

class AdminView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_COLOR)
        self.parent = parent
        self.user = user
        self.controller = AdminController()
        
        self.init_ui()

    def init_ui(self):
        # Left Sidebar Panel
        self.sidebar = tk.Frame(self, bg=CARD_BG, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand Title
        brand_label = tk.Label(
            self.sidebar,
            text="PRESENCE",
            font=FONT_TITLE,
            bg=CARD_BG,
            fg=ACCENT_COLOR
        )
        brand_label.pack(pady=(20, 2))
        
        role_label = tk.Label(
            self.sidebar,
            text="Panel Admin",
            font=FONT_BODY_BOLD,
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        )
        role_label.pack(pady=(0, 25))

        # Menu navigation buttons
        self.nav_buttons = {}
        menu_items = [
            ("users_list", "Daftar User"),
            ("registration", "Registrasi User"),
            ("biodata", "Biodata"),
        ]

        for code, label in menu_items:
            btn = create_flat_button(
                self.sidebar,
                text=label,
                bg=CARD_BG,
                fg=TEXT_SECONDARY,
                hover_bg=BORDER_COLOR,
                command=lambda c=code: self.nav_to(c)
            )
            btn.pack(fill="x", padx=10, pady=4)
            self.nav_buttons[code] = btn

        # Logout bottom separation
        tk.Frame(self.sidebar, height=1, bg=BORDER_COLOR).pack(fill="x", pady=15, side="bottom")
        
        logout_btn = create_flat_button(
            self.sidebar,
            text="Keluar",
            bg=CARD_BG,
            fg=DANGER_COLOR,
            hover_bg=BORDER_COLOR,
            command=self.parent.logout
        )
        logout_btn.pack(fill="x", padx=10, pady=5, side="bottom")

        # Right Content Container
        self.content_frame = tk.Frame(self, bg=BG_COLOR)
        self.content_frame.pack(side="right", fill="both", expand=True)

        self.nav_to("users_list")

    def nav_to(self, view_code):
        for code, btn in self.nav_buttons.items():
            if code == view_code:
                btn.config(bg=ACCENT_COLOR, fg="#FFFFFF")
            else:
                btn.config(bg=CARD_BG, fg=TEXT_SECONDARY)

        # Clear Content
        for child in self.content_frame.winfo_children():
            child.destroy()

        # Switch View
        if view_code == "users_list":
            self.show_users_list()
        elif view_code == "registration":
            self.show_registration()
        elif view_code == "biodata":
            bio = BiodataView(self.content_frame, self.user)
            bio.pack(fill="both", expand=True)

    def show_users_list(self):
        # Welcome message
        header = tk.Frame(self.content_frame, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(20, 10))
        
        tk.Label(
            header, 
            text=f"Halo, {self.user.full_name}", 
            font=FONT_SUBTITLE, 
            bg=BG_COLOR, 
            fg=TEXT_PRIMARY
        ).pack(anchor="w")
        
        tk.Label(
            header, 
            text="Role: Administrator | Kelola data dosen dan mahasiswa perkuliahan.", 
            font=FONT_BODY, 
            bg=BG_COLOR, 
            fg=TEXT_SECONDARY
        ).pack(anchor="w", pady=(2, 0))

        # Create Notebook for role tab grouping
        notebook = ttk.Notebook(self.content_frame, style="TNotebook")
        notebook.pack(fill="both", expand=True, padx=25, pady=(10, 25))

        # ------------------ Mahasiswa Tab ------------------
        mhs_tab = tk.Frame(notebook, bg=BG_COLOR)
        notebook.add(mhs_tab, text="  Mahasiswa  ")

        mhs_card = create_card(mhs_tab)
        mhs_card.pack(fill="both", expand=True, pady=(10, 0))

        mhs_cols = ("No", "Nama Lengkap", "Username", "NIM", "Email", "Tanggal Terdaftar")
        self.mhs_table = ttk.Treeview(mhs_card, columns=mhs_cols, show="headings")
        
        mhs_widths = {
            "No": 40,
            "Nama Lengkap": 200,
            "Username": 120,
            "NIM": 140,
            "Email": 200,
            "Tanggal Terdaftar": 150
        }
        for col in mhs_cols:
            self.mhs_table.heading(col, text=col)
            self.mhs_table.column(
                col, 
                width=mhs_widths.get(col, 100), 
                anchor="center" if col in ["No", "Tanggal Terdaftar", "Username", "NIM"] else "w"
            )

        mhs_vsb = ttk.Scrollbar(mhs_card, orient="vertical", command=self.mhs_table.yview)
        self.mhs_table.configure(yscrollcommand=mhs_vsb.set)
        mhs_vsb.pack(side="right", fill="y")
        self.mhs_table.pack(side="left", fill="both", expand=True)

        # ------------------ Dosen Tab ------------------
        dosen_tab = tk.Frame(notebook, bg=BG_COLOR)
        notebook.add(dosen_tab, text="  Dosen  ")

        dosen_card = create_card(dosen_tab)
        dosen_card.pack(fill="both", expand=True, pady=(10, 0))

        dosen_cols = ("No", "Nama Lengkap", "Username", "NIP", "Email", "Tanggal Terdaftar")
        self.dosen_table = ttk.Treeview(dosen_card, columns=dosen_cols, show="headings")
        
        dosen_widths = {
            "No": 40,
            "Nama Lengkap": 200,
            "Username": 120,
            "NIP": 140,
            "Email": 200,
            "Tanggal Terdaftar": 150
        }
        for col in dosen_cols:
            self.dosen_table.heading(col, text=col)
            self.dosen_table.column(
                col, 
                width=dosen_widths.get(col, 100), 
                anchor="center" if col in ["No", "Tanggal Terdaftar", "Username", "NIP"] else "w"
            )

        dosen_vsb = ttk.Scrollbar(dosen_card, orient="vertical", command=self.dosen_table.yview)
        self.dosen_table.configure(yscrollcommand=dosen_vsb.set)
        dosen_vsb.pack(side="right", fill="y")
        self.dosen_table.pack(side="left", fill="both", expand=True)

        # Populate users grouped by role
        try:
            users = self.controller.get_all_users()
            mhs_users = [u for u in users if u.role == "mahasiswa"]
            dosen_users = [u for u in users if u.role == "dosen"]

            for idx, u in enumerate(mhs_users):
                date_str = u.created_at.strftime("%d %b %Y, %H:%M") if u.created_at else "-"
                self.mhs_table.insert(
                    "",
                    "end",
                    values=(
                        idx + 1,
                        u.full_name,
                        u.username,
                        u.nim_nip,
                        u.email,
                        date_str
                    )
                )

            for idx, u in enumerate(dosen_users):
                date_str = u.created_at.strftime("%d %b %Y, %H:%M") if u.created_at else "-"
                self.dosen_table.insert(
                    "",
                    "end",
                    values=(
                        idx + 1,
                        u.full_name,
                        u.username,
                        u.nim_nip,
                        u.email,
                        date_str
                    )
                )
        except Exception as e:
            messagebox.showerror("Gagal Memuat Data", f"Gagal mengambil daftar user: {e}")


    def show_registration(self):
        # Header
        header = tk.Frame(self.content_frame, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(20, 10))
        
        tk.Label(
            header, 
            text="Registrasi User Baru", 
            font=FONT_SUBTITLE, 
            bg=BG_COLOR, 
            fg=TEXT_PRIMARY
        ).pack(anchor="w")
        
        tk.Label(
            header, 
            text="Tambahkan data mahasiswa atau dosen baru ke sistem perkuliahan.", 
            font=FONT_BODY, 
            bg=BG_COLOR, 
            fg=TEXT_SECONDARY
        ).pack(anchor="w", pady=(2, 0))

        # Centered Form Container
        form_wrapper = tk.Frame(self.content_frame, bg=BG_COLOR)
        form_wrapper.pack(fill="both", expand=True, padx=25, pady=10)

        # Center grid layout
        form_wrapper.grid_rowconfigure(0, weight=1)
        form_wrapper.grid_rowconfigure(2, weight=1)
        form_wrapper.grid_columnconfigure(0, weight=1)
        form_wrapper.grid_columnconfigure(2, weight=1)

        card = create_card(form_wrapper)
        card.grid(row=1, column=1, padx=20, pady=10, ipadx=40, ipady=25)
        
        # Configure columns inside card for grid
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)

        # 1. Role Selection (Radio Buttons)
        role_label = tk.Label(
            card,
            text="Peran / Role",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        )
        role_label.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(10, 2))
        
        self.role_var = tk.StringVar(value="mahasiswa")
        role_frame = tk.Frame(card, bg=CARD_BG)
        role_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        
        rb_mhs = tk.Radiobutton(
            role_frame,
            text="Mahasiswa",
            variable=self.role_var,
            value="mahasiswa",
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            selectcolor=BG_COLOR,
            activebackground=CARD_BG,
            activeforeground=TEXT_PRIMARY,
            font=FONT_BODY,
            bd=0,
            cursor="hand2",
            command=self.update_nim_nip_label
        )
        rb_mhs.pack(side="left", padx=(0, 20))
        
        rb_dsn = tk.Radiobutton(
            role_frame,
            text="Dosen",
            variable=self.role_var,
            value="dosen",
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            selectcolor=BG_COLOR,
            activebackground=CARD_BG,
            activeforeground=TEXT_PRIMARY,
            font=FONT_BODY,
            bd=0,
            cursor="hand2",
            command=self.update_nim_nip_label
        )
        rb_dsn.pack(side="left")

        # 2. Username (Left Column)
        tk.Label(
            card,
            text="Username",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=2, column=0, sticky="ew", padx=(0, 10), pady=(10, 2))
        
        self.username_entry = create_input_entry(card)
        self.username_entry.grid(row=3, column=0, sticky="ew", padx=(0, 10), ipady=6, pady=(0, 15))

        # 3. Password (Right Column)
        tk.Label(
            card,
            text="Password",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(10, 2))
        
        self.password_entry = create_input_entry(card, show="*")
        self.password_entry.grid(row=3, column=1, sticky="ew", padx=(10, 0), ipady=6, pady=(0, 15))

        # 4. Full Name (Left Column)
        tk.Label(
            card,
            text="Nama Lengkap",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=4, column=0, sticky="ew", padx=(0, 10), pady=(5, 2))
        
        self.fullname_entry = create_input_entry(card)
        self.fullname_entry.grid(row=5, column=0, sticky="ew", padx=(0, 10), ipady=6, pady=(0, 15))

        # 5. Email (Right Column)
        tk.Label(
            card,
            text="Email",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=(5, 2))
        
        self.email_entry = create_input_entry(card)
        self.email_entry.grid(row=5, column=1, sticky="ew", padx=(10, 0), ipady=6, pady=(0, 15))

        # 6. NIM/NIP (Full Width)
        self.nim_nip_lbl = tk.Label(
            card,
            text="Nomor Induk Mahasiswa (NIM)",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        )
        self.nim_nip_lbl.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(5, 2))
        
        self.nim_nip_entry = create_input_entry(card)
        self.nim_nip_entry.grid(row=7, column=0, columnspan=2, sticky="ew", ipady=6, pady=(0, 20))

        # Class Selection Frame (Only for Dosen)
        self.classes_frame = tk.Frame(card, bg=CARD_BG)
        tk.Label(
            self.classes_frame,
            text="Pilih Kelas Ajar (Wajib untuk Dosen)",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", pady=(0, 5))

        # Load all system classes
        try:
            self.all_classes = self.controller.get_all_classes()
        except Exception:
            self.all_classes = []

        self.class_vars = {}
        for c in self.all_classes:
            var = tk.BooleanVar(value=False)
            self.class_vars[c.id] = var
            cb = tk.Checkbutton(
                self.classes_frame,
                text=f"{c.name} ({c.code})",
                variable=var,
                bg=CARD_BG,
                fg=TEXT_PRIMARY,
                selectcolor=BG_COLOR,
                activebackground=CARD_BG,
                activeforeground=TEXT_PRIMARY,
                font=FONT_BODY,
                bd=0,
                cursor="hand2"
            )
            cb.pack(anchor="w", pady=2)

        # 7. Submit Button (Full Width, row 9)
        submit_btn = create_flat_button(
            card,
            text="DAFTARKAN PENGGUNA",
            command=self.handle_registration
        )
        submit_btn.grid(row=9, column=0, columnspan=2, sticky="ew", ipady=5, pady=(10, 0))

    def update_nim_nip_label(self):
        role = self.role_var.get()
        if role == "dosen":
            self.nim_nip_lbl.config(text="Nomor Induk Pegawai (NIP)")
            # Show class checkboxes
            self.classes_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(5, 10))
        else:
            self.nim_nip_lbl.config(text="Nomor Induk Mahasiswa (NIM)")
            # Hide class checkboxes
            self.classes_frame.grid_forget()

    def handle_registration(self):
        role = self.role_var.get()
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        fullname = self.fullname_entry.get().strip()
        email = self.email_entry.get().strip()
        nim_nip = self.nim_nip_entry.get().strip()

        # Collect selected class IDs
        selected_class_ids = []
        if role == "dosen":
            for cid, var in self.class_vars.items():
                if var.get():
                    selected_class_ids.append(cid)
            
            if not selected_class_ids:
                messagebox.showwarning("Peringatan", "Harap pilih minimal satu kelas ajar untuk Dosen.")
                return

        success, msg = self.controller.register_user(
            username=username,
            password=password,
            full_name=fullname,
            email=email,
            role=role,
            nim_nip=nim_nip,
            selected_class_ids=selected_class_ids
        )

        if success:
            messagebox.showinfo("Berhasil", msg)
            # Clear fields
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.fullname_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.nim_nip_entry.delete(0, tk.END)
            for var in self.class_vars.values():
                var.set(False)
            # Navigate to list to see the update
            self.nav_to("users_list")
        else:
            messagebox.showerror("Gagal Registrasi", msg)
