import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from view.styles import (
    BG_COLOR, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, ACCENT_COLOR, ACCENT_HOVER,
    SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR, BORDER_COLOR, WHITE_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_HEADER, FONT_BODY, FONT_BODY_BOLD, FONT_OTP, FONT_CARD_VAL,
    create_card, create_flat_button, create_input_entry
)
from controller.lecturer_controller import LecturerController
from view.biodata_view import BiodataView
from model.repositories import SessionRepository, AttendanceRepository, ClassRepository

class LecturerView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_COLOR)
        self.parent = parent
        self.user = user
        self.controller = LecturerController(user.id)
        
        # State values
        self.active_session = None
        self.countdown_timer_id = None
        
        self.init_ui()

    def init_ui(self):
        # Sidebar Frame (Left Navigation)
        self.sidebar = tk.Frame(self, bg=CARD_BG, width=220, highlightbackground=BORDER_COLOR, highlightthickness=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # App Identity in Sidebar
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
            text="Panel Dosen",
            font=FONT_BODY_BOLD,
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        )
        role_label.pack(pady=(0, 25))

        # Nav Buttons list
        self.nav_buttons = {}
        menu_items = [
            ("dashboard", "Dashboard"),
            ("create_session", "Buat Sesi"),
            ("attendance_history", "Rekap Kehadiran"),
            ("leave_requests", "Persetujuan Izin"),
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

        # Separator line at sidebar bottom
        tk.Frame(self.sidebar, height=1, bg=BORDER_COLOR).pack(fill="x", pady=15, side="bottom")
        
        # Logout button in sidebar
        logout_btn = create_flat_button(
            self.sidebar,
            text="Keluar",
            bg=CARD_BG,
            fg=DANGER_COLOR,
            hover_bg=BORDER_COLOR,
            command=self.parent.logout
        )
        logout_btn.pack(fill="x", padx=10, pady=5, side="bottom")

        # Main Content Frame (Right side)
        self.content_frame = tk.Frame(self, bg=BG_COLOR)
        self.content_frame.pack(side="right", fill="both", expand=True)

        # Go to default view
        self.nav_to("dashboard")

    def nav_to(self, view_code):
        # Cancel any countdown tracking if not on session creation view
        # Reset colors of navigation buttons
        for code, btn in self.nav_buttons.items():
            if code == view_code:
                btn.config(bg=ACCENT_COLOR, fg="#FFFFFF")
            else:
                btn.config(bg=CARD_BG, fg=TEXT_SECONDARY)

        # Clear Content Frame
        for child in self.content_frame.winfo_children():
            child.destroy()

        # Route View
        if view_code == "dashboard":
            self.show_dashboard()
        elif view_code == "create_session":
            self.show_create_session()
        elif view_code == "attendance_history":
            self.show_attendance_history()
        elif view_code == "leave_requests":
            self.show_leave_requests()
        elif view_code == "biodata":
            bio = BiodataView(self.content_frame, self.user)
            bio.pack(fill="both", expand=True)

    def show_dashboard(self):
        # Header Welcome Banner
        header = tk.Frame(self.content_frame, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(20, 15))
        
        tk.Label(header, text=f"Selamat Datang, {self.user.full_name}", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(header, text=f"Role: Dosen | NIP: {self.user.nim_nip} • Kelola kelas perkuliahan Anda.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Cards Container Grid
        cards_panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        cards_panel.pack(fill="x", padx=25, pady=10)
        
        classes = self.controller.get_classes()
        stats = self.controller.get_attendance_stats()
        leaves = self.controller.get_pending_leave_requests()
        
        # Calculate stats
        total_classes = len(classes)
        avg_rate = 0.0
        if stats:
            avg_rate = sum(item["percentage"] for item in stats) / len(stats)
            
        # Card 1: Total Kelas
        c1 = create_card(cards_panel)
        c1.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(c1, text="Total Kelas Diajar", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_SECONDARY).pack(pady=(15, 5))
        tk.Label(c1, text=str(total_classes), font=FONT_CARD_VAL, bg=CARD_BG, fg=ACCENT_COLOR).pack(pady=(0, 15))

        # Card 2: Permohonan Izin Pending
        c2 = create_card(cards_panel)
        c2.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(c2, text="Persetujuan Izin Pending", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_SECONDARY).pack(pady=(15, 5))
        tk.Label(c2, text=str(len(leaves)), font=FONT_CARD_VAL, bg=CARD_BG, fg=WARNING_COLOR).pack(pady=(0, 15))

        # Card 3: Rata-rata Kehadiran
        c3 = create_card(cards_panel)
        c3.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(c3, text="Rerata Kehadiran Kelas", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_SECONDARY).pack(pady=(15, 5))
        tk.Label(c3, text=f"{round(avg_rate, 1)}%", font=FONT_CARD_VAL, bg=CARD_BG, fg=SUCCESS_COLOR).pack(pady=(0, 15))

        # Chart Section (Unique UI Canvas visualization)
        chart_card = create_card(self.content_frame)
        chart_card.pack(fill="both", expand=True, padx=25, pady=(15, 25))
        
        tk.Label(
            chart_card,
            text="Visualisasi Persentase Kehadiran Berdasarkan Kelas",
            font=FONT_HEADER,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", padx=15, pady=10)

        # Draw beautiful canvas bars
        canvas = tk.Canvas(chart_card, bg=CARD_BG, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self.update_idletasks() # Ensure dimensions are calculated
        self.draw_chart(canvas, stats)

    def draw_chart(self, canvas, stats):
        canvas.delete("all")
        if not stats:
            canvas.create_text(250, 100, text="Belum ada data presensi yang masuk.", fill=TEXT_SECONDARY, font=FONT_HEADER)
            return

        # Dimensions & parameters
        x_start = 60
        y_start = 30
        chart_height = 160
        bar_width = 45
        gap = 60
        
        # Axes Lines
        canvas.create_line(x_start, y_start, x_start, y_start + chart_height, fill=BORDER_COLOR)
        canvas.create_line(
            x_start, y_start + chart_height,
            x_start + len(stats) * (bar_width + gap) + 40, y_start + chart_height,
            fill=BORDER_COLOR
        )

        # Draw gridlines & labels for Y Axis
        for val in [0, 25, 50, 75, 100]:
            y_pos = y_start + chart_height - int((val / 100) * chart_height)
            canvas.create_line(x_start - 5, y_pos, x_start, y_pos, fill=BORDER_COLOR)
            canvas.create_text(x_start - 25, y_pos, text=f"{val}%", fill=TEXT_SECONDARY, font=FONT_BODY)
            if val > 0:
                canvas.create_line(
                    x_start, y_pos,
                    x_start + len(stats) * (bar_width + gap) + 30, y_pos,
                    fill=BORDER_COLOR, dash=(2, 4)
                )

        # Draw stats bars
        for idx, item in enumerate(stats):
            name = item["class_name"]
            percentage = item["percentage"]
            
            x1 = x_start + 25 + idx * (bar_width + gap)
            y1 = y_start + chart_height - int((percentage / 100) * chart_height)
            x2 = x1 + bar_width
            y2 = y_start + chart_height

            # Accent Indigo Fill
            canvas.create_rectangle(x1, y1, x2, y2, fill=ACCENT_COLOR, outline="", activefill=ACCENT_HOVER)
            # Value text
            canvas.create_text(x1 + bar_width/2, y1 - 10, text=f"{percentage}%", fill=TEXT_PRIMARY, font=FONT_BODY_BOLD)
            # Class Code or Name Tag
            display_name = name[:15] + "..." if len(name) > 17 else name
            canvas.create_text(x1 + bar_width/2, y2 + 15, text=display_name, fill=WHITE_MUTED, font=FONT_BODY, width=bar_width + gap - 10)

    def show_create_session(self):
        # Header
        panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        panel.pack(fill="x", padx=25, pady=(20, 15))
        tk.Label(panel, text="Pembuatan Sesi Kelas Baru", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(panel, text="Pilih kelas kuliah dan tentukan tipe sesi presensi yang ingin dibuat.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Main Split Section
        split_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        split_frame.pack(fill="both", expand=True, padx=25, pady=10)

        # Left Column: Configuration Form
        config_card = create_card(split_frame)
        config_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(config_card, text="Konfigurasi Sesi", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=15, pady=(15, 5))
        
        # Class Selection Combobox
        tk.Label(config_card, text="Pilih Kelas", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=15, pady=(10, 2))
        
        classes = self.controller.get_classes()
        class_options = [f"{c.name} ({c.code})" for c in classes]
        self.class_combo = ttk.Combobox(config_card, values=class_options, state="readonly", font=FONT_BODY)
        self.class_combo.pack(fill="x", padx=15, pady=(0, 15))
        if class_options:
            self.class_combo.current(0)

        # Presence Type Selection (Radio Buttons)
        tk.Label(config_card, text="Tipe Presensi", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.session_type_var = tk.StringVar(value="otp")
        type_frame = tk.Frame(config_card, bg=CARD_BG)
        type_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        rb_otp = tk.Radiobutton(
            type_frame,
            text="OTP (Mandiri Mahasiswa)",
            variable=self.session_type_var,
            value="otp",
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            selectcolor=BG_COLOR,
            activebackground=CARD_BG,
            activeforeground=TEXT_PRIMARY,
            font=FONT_BODY,
            bd=0,
            cursor="hand2",
            command=self.toggle_session_type
        )
        rb_otp.pack(side="left", padx=(0, 15))
        
        rb_man = tk.Radiobutton(
            type_frame,
            text="Manual oleh Dosen",
            variable=self.session_type_var,
            value="manual",
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
            selectcolor=BG_COLOR,
            activebackground=CARD_BG,
            activeforeground=TEXT_PRIMARY,
            font=FONT_BODY,
            bd=0,
            cursor="hand2",
            command=self.toggle_session_type
        )
        rb_man.pack(side="left")

        # Duration Entry
        self.duration_lbl = tk.Label(config_card, text="Durasi Kode OTP (Menit)", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w")
        self.duration_lbl.pack(fill="x", padx=15, pady=(5, 2))
        self.duration_combo = ttk.Combobox(config_card, values=["5", "10", "15", "30", "60"], state="readonly", font=FONT_BODY)
        self.duration_combo.pack(fill="x", padx=15, pady=(0, 25))
        self.duration_combo.current(1)  # Default 10 minutes

        # Submit Trigger Button
        self.gen_btn = create_flat_button(
            config_card,
            text="BUAT SESI PRESENSI",
            command=self.handle_generate_session
        )
        self.gen_btn.pack(fill="x", padx=15, pady=(0, 20), ipady=5)

        # Right Column: Active Session Code Display Panel
        self.active_session_card = create_card(split_frame)
        self.active_session_card.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.update_active_session_display()

    def toggle_session_type(self):
        t = self.session_type_var.get()
        if t == "manual":
            self.duration_combo.config(state="disabled")
        else:
            self.duration_combo.config(state="readonly")

    def update_active_session_display(self):
        # Clear right card
        for child in self.active_session_card.winfo_children():
            child.destroy()

        if not self.active_session:
            # Standby message
            tk.Label(
                self.active_session_card,
                text="Tidak Ada Sesi Aktif",
                font=FONT_HEADER,
                bg=CARD_BG,
                fg=TEXT_SECONDARY
            ).pack(expand=True)
            return

        # If session is active
        tk.Label(self.active_session_card, text="Sesi Presensi Aktif", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY).pack(pady=(20, 10))
        
        # Display OTP
        otp_card = tk.Frame(self.active_session_card, bg=BG_COLOR, highlightbackground=BORDER_COLOR, highlightthickness=1)
        otp_card.pack(padx=20, pady=10, ipadx=20, ipady=10)
        
        tk.Label(otp_card, text=self.active_session.otp_code, font=FONT_OTP, bg=BG_COLOR, fg=ACCENT_COLOR).pack()

        # Remaining Time Count
        self.time_left_lbl = tk.Label(self.active_session_card, text="Menghitung waktu mundur...", font=FONT_BODY, bg=CARD_BG, fg=TEXT_SECONDARY)
        self.time_left_lbl.pack(pady=10)

        # Cancel/Stop Session Early
        create_flat_button(
            self.active_session_card,
            text="AKHIRI SESI SEKARANG",
            bg=DANGER_COLOR,
            hover_bg="#DC2626",
            command=self.handle_close_session
        ).pack(pady=(15, 20))

        # Start countdown update loop
        self.update_countdown()

    def update_countdown(self):
        if not self.active_session:
            return

        # Check time diff
        time_diff = self.active_session.expires_at - datetime.now()
        seconds_left = int(time_diff.total_seconds())

        if seconds_left <= 0:
            # Expired session
            SessionRepository.update_status(self.active_session.id, "expired")
            self.active_session = None
            self.update_active_session_display()
            messagebox.showinfo("Sesi Berakhir", "Batas waktu sesi presensi telah berakhir.")
            return

        mins, secs = divmod(seconds_left, 60)
        self.time_left_lbl.config(text=f"Berlaku hingga: {self.active_session.expires_at.strftime('%H:%M:%S')}\nSisa Waktu: {mins:02d}:{secs:02d}")
        
        # Trigger redraw loop
        if self.countdown_timer_id:
            self.after_cancel(self.countdown_timer_id)
        self.countdown_timer_id = self.after(1000, self.update_countdown)

    def handle_generate_session(self):
        class_idx = self.class_combo.current()
        if class_idx < 0:
            messagebox.showwarning("Peringatan", "Harap pilih kelas terlebih dahulu!")
            return

        selected_class = self.controller.get_classes()[class_idx]
        session_type = self.session_type_var.get()
        duration = int(self.duration_combo.get()) if session_type == "otp" else 0

        # Generate new session using controller
        try:
            self.active_session = self.controller.generate_presence_session(selected_class.id, duration, session_type)
            
            if session_type == "manual":
                self.active_session = None  # No active countdown for manual sessions
                self.update_active_session_display()
                messagebox.showinfo("Sesi Dibuat", f"Sesi manual kelas '{selected_class.name}' berhasil dibuat!\nSilakan isi kehadiran mahasiswa pada menu 'Rekap & Riwayat Presensi'.")
                # Navigate to the history tab to mark attendance
                self.nav_to("attendance_history")
            else:
                self.update_active_session_display()
                messagebox.showinfo("Sesi Dibuat", f"Sesi kelas '{selected_class.name}' berhasil dibuka!\nSilakan berikan kode OTP '{self.active_session.otp_code}' ke mahasiswa.")
        except Exception as e:
            messagebox.showerror("Gagal", f"Gagal membuat sesi presensi: {e}")

    def handle_close_session(self):
        if not self.active_session:
            return
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin mengakhiri sesi presensi ini lebih cepat?"):
            try:
                SessionRepository.update_status(self.active_session.id, "expired")
                self.active_session = None
                if self.countdown_timer_id:
                    self.after_cancel(self.countdown_timer_id)
                self.update_active_session_display()
                messagebox.showinfo("Sukses", "Sesi presensi dihentikan.")
            except Exception as e:
                messagebox.showerror("Gagal", f"Gagal menghentikan sesi: {e}")

    def show_attendance_history(self):
        # Header
        panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        panel.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(panel, text="Rekap & Riwayat Presensi Kehadiran", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        
        # Dropdown selections: Class and Session
        select_panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        select_panel.pack(fill="x", padx=25, pady=10)

        # Classes taught
        classes = self.controller.get_classes()
        class_opts = [f"{c.name} ({c.code})" for c in classes]

        tk.Label(select_panel, text="Filter Kelas:", font=FONT_BODY_BOLD, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(side="left", padx=(0, 5))
        self.history_class_combo = ttk.Combobox(select_panel, values=class_opts, state="readonly", font=FONT_BODY, width=22)
        self.history_class_combo.pack(side="left", padx=(0, 15))
        self.history_class_combo.bind("<<ComboboxSelected>>", self.on_history_class_selected)

        # Sessions of that class
        tk.Label(select_panel, text="Pilih Sesi:", font=FONT_BODY_BOLD, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(side="left", padx=(0, 5))
        self.history_session_combo = ttk.Combobox(select_panel, state="readonly", font=FONT_BODY, width=28)
        self.history_session_combo.pack(side="left", padx=(0, 15))
        self.history_session_combo.bind("<<ComboboxSelected>>", self.load_session_attendance)

        # Table Card Panel
        table_card = create_card(self.content_frame)
        table_card.pack(fill="both", expand=True, padx=25, pady=(5, 10))

        # Scrollable table/treeview setup
        cols = ("No", "Nama Mahasiswa", "NIM", "Waktu Check-in", "Status Kehadiran", "Catatan")
        self.history_table = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")
        
        # Column spacing
        col_widths = {
            "No": 40,
            "Nama Mahasiswa": 220,
            "NIM": 110,
            "Waktu Check-in": 150,
            "Status Kehadiran": 120,
            "Catatan": 200
        }
        for c in cols:
            self.history_table.heading(c, text=c)
            self.history_table.column(c, width=col_widths.get(c, 100), anchor="center" if c not in ["Nama Mahasiswa", "Catatan"] else "w")

        # Scrollbars
        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.history_table.yview)
        self.history_table.configure(yscrollcommand=vsb.set)

        vsb.pack(side="right", fill="y")
        self.history_table.pack(side="left", fill="both", expand=True)

        # Control Panel: Modify attendance status manually
        ctrl_panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        ctrl_panel.pack(fill="x", padx=25, pady=(5, 20))

        create_flat_button(
            ctrl_panel,
            text="Ubah Status Kehadiran",
            command=self.handle_edit_status
        ).pack(side="right")

        # Default loading triggers
        if class_opts:
            self.history_class_combo.current(0)
            self.on_history_class_selected()

    def on_history_class_selected(self, event=None):
        idx = self.history_class_combo.current()
        if idx < 0:
            return
        c = self.controller.get_classes()[idx]
        
        # Fetch sessions
        conn = Database.get_connection()
        sessions = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, created_at, otp_code, status FROM sessions WHERE class_id = %s ORDER BY created_at DESC",
                    (c.id,)
                )
                for row in cur.fetchall():
                    # Format: 2026-06-24 21:00 (OTP: 123456) [Expired]
                    dt_str = row[1].strftime('%d %b %Y, %H:%M')
                    status_lbl = "Aktif" if row[3] == "active" else "Selesai"
                    sessions.append({
                        "id": row[0],
                        "display": f"{dt_str} (OTP: {row[2]}) [{status_lbl}]"
                    })
        finally:
            conn.close()

        self.current_sessions_list = sessions
        displays = [s["display"] for s in sessions]
        self.history_session_combo.config(values=displays)
        
        # Clear table
        for item in self.history_table.get_children():
            self.history_table.delete(item)

        if displays:
            self.history_session_combo.current(0)
            self.load_session_attendance()
        else:
            self.history_session_combo.set("")

    def load_session_attendance(self, event=None):
        s_idx = self.history_session_combo.current()
        if s_idx < 0:
            return
        
        session_id = self.current_sessions_list[s_idx]["id"]
        records = self.controller.get_attendance_records(session_id)
        
        # Clear table
        for item in self.history_table.get_children():
            self.history_table.delete(item)
            
        status_indo = {
            'present': 'Hadir',
            'sick': 'Sakit',
            'permit': 'Izin',
            'absent': 'Alpa'
        }

        for idx, r in enumerate(records):
            time_str = r["checkin_time"].strftime("%H:%M:%S") if r["checkin_time"] else "-"
            self.history_table.insert(
                "",
                "end",
                iid=str(r["attendance_id"]),
                values=(
                    idx + 1,
                    r["student_name"],
                    r["nim"],
                    time_str,
                    status_indo.get(r["status"], r["status"]),
                    r["notes"] or ""
                )
            )

    def handle_edit_status(self):
        selected = self.history_table.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih baris mahasiswa pada tabel terlebih dahulu!")
            return
            
        att_id = int(selected[0])
        
        # Status Switch Dialog Window
        dlg = tk.Toplevel(self)
        dlg.title("Ubah Status")
        dlg.geometry("320x180")
        dlg.configure(bg=CARD_BG)
        dlg.transient(self)
        dlg.grab_set()

        tk.Label(dlg, text="Pilih Status Kehadiran Baru:", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY).pack(pady=(15, 10))
        
        status_var = tk.StringVar(value="present")
        statuses = [("Hadir", "present"), ("Sakit", "sick"), ("Izin", "permit"), ("Alpa", "absent")]
        
        for text, val in statuses:
            tk.Radiobutton(
                dlg, text=text, value=val, variable=status_var,
                bg=CARD_BG, fg=TEXT_PRIMARY, selectcolor=CARD_BG,
                activebackground=CARD_BG, activeforeground=TEXT_PRIMARY, font=FONT_BODY
            ).pack(anchor="w", padx=40, pady=3)

        def save_status():
            new_val = status_var.get()
            conn = Database.get_connection()
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE attendances SET status = %s, notes = 'Diubah manual oleh Dosen' WHERE id = %s",
                        (new_val, att_id)
                    )
                conn.commit()
                messagebox.showinfo("Sukses", "Status kehadiran berhasil diperbarui.")
                dlg.destroy()
                self.load_session_attendance()
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Gagal", f"Gagal memperbarui status: {e}")
            finally:
                conn.close()

        create_flat_button(dlg, text="SIMPAN PERUBAHAN", command=save_status).pack(pady=(15, 10))

    def show_leave_requests(self):
        # Header
        panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        panel.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(panel, text="Persetujuan Surat Izin & Sakit", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(panel, text="Daftar surat pengajuan perizinan mahasiswa kelas kuliah Anda.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Leaves Table Card
        table_card = create_card(self.content_frame)
        table_card.pack(fill="both", expand=True, padx=25, pady=10)

        cols = ("No", "Nama Mahasiswa", "NIM", "Kelas", "Tipe", "Alasan / Keterangan", "Tanggal Pengajuan")
        self.leaves_table = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")
        
        col_widths = {
            "No": 40,
            "Nama Mahasiswa": 180,
            "NIM": 100,
            "Kelas": 180,
            "Tipe": 80,
            "Alasan / Keterangan": 240,
            "Tanggal Pengajuan": 120
        }
        for c in cols:
            self.leaves_table.heading(c, text=c)
            self.leaves_table.column(c, width=col_widths.get(c, 100), anchor="center" if c not in ["Nama Mahasiswa", "Alasan / Keterangan"] else "w")

        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.leaves_table.yview)
        self.leaves_table.configure(yscrollcommand=vsb.set)

        vsb.pack(side="right", fill="y")
        self.leaves_table.pack(side="left", fill="both", expand=True)

        # Buttons Control Panel
        btn_panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        btn_panel.pack(fill="x", padx=25, pady=(5, 25))

        create_flat_button(
            btn_panel,
            text="SETUJUI IZIN",
            bg=SUCCESS_COLOR,
            hover_bg="#059669",
            command=lambda: self.process_leave(True)
        ).pack(side="right", padx=(10, 0))

        create_flat_button(
            btn_panel,
            text="TOLAK PERMOHONAN",
            bg=DANGER_COLOR,
            hover_bg="#DC2626",
            command=lambda: self.process_leave(False)
        ).pack(side="right")

        self.load_leave_requests()

    def load_leave_requests(self):
        # Clear table
        for item in self.leaves_table.get_children():
            self.leaves_table.delete(item)

        requests = self.controller.get_pending_leave_requests()
        type_lbl = {'sick': 'Sakit', 'permit': 'Izin'}

        for idx, r in enumerate(requests):
            date_str = r["request_date"].strftime("%d-%m-%Y") if isinstance(r["request_date"], (date, datetime)) else str(r["request_date"])
            self.leaves_table.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    idx + 1,
                    r["student_name"],
                    r["nim"],
                    r["class_name"],
                    type_lbl.get(r["type"], r["type"]),
                    r["reason"],
                    date_str
                )
            )

    def process_leave(self, approve):
        selected = self.leaves_table.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih surat permohonan pada tabel terlebih dahulu!")
            return
            
        req_id = int(selected[0])
        action = "menyetujui" if approve else "menolak"
        
        if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin {action} permohonan izin ini?"):
            success = self.controller.handle_leave_request(req_id, approve)
            if success:
                messagebox.showinfo("Sukses", f"Permohonan izin berhasil di-{action}!")
                self.load_leave_requests()
            else:
                messagebox.showerror("Gagal", "Terjadi kesalahan saat memproses permohonan izin.")
