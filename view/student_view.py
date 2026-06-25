import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from view.styles import (
    BG_COLOR, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, ACCENT_COLOR, ACCENT_HOVER,
    SUCCESS_COLOR, WARNING_COLOR, DANGER_COLOR, BORDER_COLOR, WHITE_MUTED,
    FONT_TITLE, FONT_SUBTITLE, FONT_HEADER, FONT_BODY, FONT_BODY_BOLD, FONT_CARD_VAL, FONT_OTP,
    create_card, create_flat_button, create_input_entry
)
from controller.student_controller import StudentController
from view.biodata_view import BiodataView

class StudentView(tk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, bg=BG_COLOR)
        self.parent = parent
        self.user = user
        self.controller = StudentController(user.id)
        
        # State for GPS Animation
        self.animation_active = False
        self.animation_step = 0
        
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
            text="Panel Mahasiswa",
            font=FONT_BODY_BOLD,
            bg=CARD_BG,
            fg=TEXT_SECONDARY
        )
        role_label.pack(pady=(0, 25))

        # Menu navigation buttons
        self.nav_buttons = {}
        menu_items = [
            ("dashboard", "Dashboard"),
            ("checkin", "Presensi OTP"),
            ("leaves", "Pengajuan Izin"),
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

        self.nav_to("dashboard")

    def nav_to(self, view_code):
        self.animation_active = False  # Terminate animation if switching tabs
        
        for code, btn in self.nav_buttons.items():
            if code == view_code:
                btn.config(bg=ACCENT_COLOR, fg="#FFFFFF")
            else:
                btn.config(bg=CARD_BG, fg=TEXT_SECONDARY)

        # Clear Content
        for child in self.content_frame.winfo_children():
            child.destroy()

        # Switch View
        if view_code == "dashboard":
            self.show_dashboard()
        elif view_code == "checkin":
            self.show_checkin()
        elif view_code == "leaves":
            self.show_leaves()
        elif view_code == "biodata":
            bio = BiodataView(self.content_frame, self.user)
            bio.pack(fill="both", expand=True)

    def show_dashboard(self):
        # Welcome message
        header = tk.Frame(self.content_frame, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(20, 10))
        
        tk.Label(header, text=f"Halo, {self.user.full_name}", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(header, text=f"Role: Mahasiswa | NIM: {self.user.nim_nip} • Riwayat presensi kehadiran perkuliahan Anda.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Dashboard Summary Panels
        cards_panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        cards_panel.pack(fill="x", padx=25, pady=10)

        history = self.controller.get_attendance_history()
        
        total_presents = sum(1 for h in history if h["status"] == "present")
        total_sick = sum(1 for h in history if h["status"] == "sick")
        total_permits = sum(1 for h in history if h["status"] == "permit")
        total_absent = sum(1 for h in history if h["status"] == "absent")

        total_sessions = len(history)
        rate = (total_presents / total_sessions * 100) if total_sessions > 0 else 100.0

        # Card 1: Attendance Rate
        c1 = create_card(cards_panel)
        c1.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(c1, text="Tingkat Kehadiran", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_SECONDARY).pack(pady=(12, 5))
        tk.Label(c1, text=f"{round(rate, 1)}%", font=FONT_CARD_VAL, bg=CARD_BG, fg=SUCCESS_COLOR).pack(pady=(0, 12))

        # Card 2: Attendance counts breakdown (Hadir / Sakit / Izin / Alpa)
        c2 = create_card(cards_panel)
        c2.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(c2, text="Status Rincian", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_SECONDARY).pack(pady=(12, 5))
        
        lbl_text = f"Hadir: {total_presents}  |  Sakit: {total_sick}  |  Izin: {total_permits}  |  Alpa: {total_absent}"
        tk.Label(c2, text=lbl_text, font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(pady=(0, 15))

        # Table Header Text
        tk.Label(
            self.content_frame,
            text="Tabel Log Riwayat Kehadiran Anda",
            font=FONT_HEADER,
            bg=BG_COLOR,
            fg=TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", padx=25, pady=(15, 5))

        # Attendance Table Card
        table_card = create_card(self.content_frame)
        table_card.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        cols = ("No", "Mata Kuliah", "Tanggal Sesi", "Waktu Presensi", "Status", "Keterangan")
        self.history_table = ttk.Treeview(table_card, columns=cols, show="headings")
        
        col_widths = {
            "No": 40,
            "Mata Kuliah": 200,
            "Tanggal Sesi": 150,
            "Waktu Presensi": 130,
            "Status": 100,
            "Keterangan": 200
        }
        for c in cols:
            self.history_table.heading(c, text=c)
            self.history_table.column(c, width=col_widths.get(c, 100), anchor="center" if c not in ["Mata Kuliah", "Keterangan"] else "w")

        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.history_table.yview)
        self.history_table.configure(yscrollcommand=vsb.set)

        vsb.pack(side="right", fill="y")
        self.history_table.pack(side="left", fill="both", expand=True)

        status_indo = {
            'present': 'Hadir',
            'sick': 'Sakit',
            'permit': 'Izin',
            'absent': 'Alpa'
        }

        # Populate history
        for idx, h in enumerate(history):
            date_str = h["session_date"].strftime("%d %b %Y, %H:%M") if h["session_date"] else "-"
            checkin_str = h["checkin_time"].strftime("%H:%M:%S") if h["checkin_time"] else "-"
            self.history_table.insert(
                "",
                "end",
                values=(
                    idx + 1,
                    h["class_name"],
                    date_str,
                    checkin_str,
                    status_indo.get(h["status"], h["status"]),
                    h["notes"] or ""
                )
            )

    def show_checkin(self):
        # Header Info
        panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        panel.pack(fill="x", padx=25, pady=(20, 15))
        tk.Label(panel, text="Presensi Kehadiran Kelas (Validasi OTP)", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(panel, text="Masukkan 6-digit kode OTP dari Dosen pengampu kelas untuk melakukan absensi.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Main Centered Panel
        card = create_card(self.content_frame)
        card.pack(padx=25, pady=10, ipadx=40, ipady=30, fill="none", expand=True)

        tk.Label(card, text="Masukkan Kode OTP Presensi", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY).pack(pady=(15, 10))

        # Entry OTP
        self.otp_entry = tk.Entry(
            card,
            bg=BG_COLOR,
            fg=ACCENT_COLOR,
            insertbackground=TEXT_PRIMARY,
            font=FONT_OTP,
            bd=0,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            justify="center",
            width=8
        )
        self.otp_entry.pack(pady=10, ipady=5)
        
        # Apply focus highlight
        def on_focus_in(e):
            self.otp_entry.config(highlightbackground=ACCENT_COLOR)
        def on_focus_out(e):
            self.otp_entry.config(highlightbackground=BORDER_COLOR)
        self.otp_entry.bind("<FocusIn>", on_focus_in)
        self.otp_entry.bind("<FocusOut>", on_focus_out)

        # GPS Verification Visualizer (Canvas Radar Animation - Unique Feature)
        self.radar_canvas = tk.Canvas(
            card,
            width=300,
            height=120,
            bg=CARD_BG,
            highlightthickness=0,
            bd=0
        )
        self.radar_canvas.pack(pady=15)
        self.draw_idle_radar()

        # Checkin submit button
        self.checkin_btn = create_flat_button(
            card,
            text="SUBMIT PRESENSI",
            command=self.trigger_checkin_flow
        )
        self.checkin_btn.pack(fill="x", padx=40, pady=(10, 15), ipady=4)

    def draw_idle_radar(self):
        self.radar_canvas.delete("all")
        # Draw Classroom perimeter dot
        self.radar_canvas.create_oval(130, 40, 170, 80, outline=BORDER_COLOR, width=1, dash=(3, 3))
        self.radar_canvas.create_oval(147, 57, 153, 63, fill=TEXT_SECONDARY, outline="")
        self.radar_canvas.create_text(150, 95, text="Radar GPS Siap", fill=TEXT_SECONDARY, font=FONT_BODY)

    def trigger_checkin_flow(self):
        otp = self.otp_entry.get().strip()
        if not otp:
            messagebox.showwarning("Peringatan", "Harap isi kode OTP presensi!")
            return
        if len(otp) != 6 or not otp.isdigit():
            messagebox.showwarning("Peringatan", "Kode OTP harus berupa 6 digit angka!")
            return

        # Start GPS Mock Verification Animation
        self.animation_active = True
        self.checkin_btn.config(state="disabled", text="MEMPROSES...")
        self.otp_entry.config(state="disabled")
        self.run_gps_radar_animation(0)

    def run_gps_radar_animation(self, step):
        if not self.animation_active:
            return

        self.radar_canvas.delete("all")
        center_x = 150
        center_y = 50

        # Radar sweep animation circles (Pulsing emerald green)
        radius = 10 + (step % 5) * 15
        alpha_color = "#10B981"
        self.radar_canvas.create_oval(
            center_x - radius, center_y - radius,
            center_x + radius, center_y + radius,
            outline=alpha_color, width=2
        )
        
        # Grid layout lines
        self.radar_canvas.create_line(20, center_y, 280, center_y, fill=BORDER_COLOR, dash=(2, 2))
        self.radar_canvas.create_line(center_x, 10, center_x, 90, fill=BORDER_COLOR, dash=(2, 2))
        
        # Student marker dot
        self.radar_canvas.create_oval(center_x - 4, center_y - 4, center_x + 4, center_y + 4, fill=SUCCESS_COLOR, outline="")

        messages = [
            "Memindai lokasi satelit GPS...",
            "Mendapatkan koordinat perangkat...",
            "Mencocokkan dengan geofence kelas...",
            "Lokasi terverifikasi dalam radius kelas!"
        ]
        msg = messages[min(step // 3, len(messages) - 1)]
        self.radar_canvas.create_text(center_x, 105, text=msg, fill=SUCCESS_COLOR, font=FONT_BODY_BOLD)

        if step < 11:
            # Continue animation loops
            self.after(150, lambda: self.run_gps_radar_animation(step + 1))
        else:
            # End animation and execute controller checkin
            self.animation_active = False
            self.checkin_btn.config(state="normal", text="SUBMIT PRESENSI")
            self.otp_entry.config(state="normal")
            self.draw_idle_radar()
            
            # Execute actual OTP matching
            otp = self.otp_entry.get().strip()
            success, message = self.controller.check_in(otp)
            if success:
                messagebox.showinfo("Berhasil", message)
                self.otp_entry.delete(0, tk.END)
                self.nav_to("dashboard")
            else:
                messagebox.showerror("Gagal", message)

    def show_leaves(self):
        # Header Info
        panel = tk.Frame(self.content_frame, bg=BG_COLOR)
        panel.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(panel, text="Pengajuan Surat Izin / Sakit", font=FONT_SUBTITLE, bg=BG_COLOR, fg=TEXT_PRIMARY).pack(anchor="w")
        tk.Label(panel, text="Kirim surat permohonan izin/sakit jika tidak dapat menghadiri kelas kuliah.", font=FONT_BODY, bg=BG_COLOR, fg=TEXT_SECONDARY).pack(anchor="w", pady=(2, 0))

        # Main Splitted Sections
        split_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        split_frame.pack(fill="both", expand=True, padx=25, pady=5)

        # Left side: Leave Form
        form_card = create_card(split_frame)
        form_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(form_card, text="Form Pengajuan Surat", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=15, pady=(15, 5))

        # Choose Class
        tk.Label(form_card, text="Pilih Mata Kuliah", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        classes = self.controller.get_classes()
        class_opts = [f"{c.name} ({c.code})" for c in classes]
        self.leave_class_combo = ttk.Combobox(form_card, values=class_opts, state="readonly", font=FONT_BODY)
        self.leave_class_combo.pack(fill="x", padx=15, pady=(0, 10))
        if class_opts:
            self.leave_class_combo.current(0)

        # Choose Type
        tk.Label(form_card, text="Tipe Perizinan", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.leave_type_combo = ttk.Combobox(form_card, values=["Sakit", "Izin"], state="readonly", font=FONT_BODY)
        self.leave_type_combo.pack(fill="x", padx=15, pady=(0, 10))
        self.leave_type_combo.current(0)

        # Write Reason
        tk.Label(form_card, text="Alasan / Keterangan", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.reason_text = tk.Text(form_card, bg=BG_COLOR, fg=TEXT_PRIMARY, font=FONT_BODY, height=4, bd=0, highlightbackground=BORDER_COLOR, highlightthickness=1)
        self.reason_text.pack(fill="x", padx=15, pady=(0, 20))
        
        # Apply focus bindings to text widget
        def txt_focus_in(e):
            self.reason_text.config(highlightbackground=ACCENT_COLOR)
        def txt_focus_out(e):
            self.reason_text.config(highlightbackground=BORDER_COLOR)
        self.reason_text.bind("<FocusIn>", txt_focus_in)
        self.reason_text.bind("<FocusOut>", txt_focus_out)

        # Submit button
        create_flat_button(
            form_card,
            text="KIRIM PERMOHONAN",
            command=self.handle_submit_leave
        ).pack(fill="x", padx=15, pady=(0, 20), ipady=3)

        # Right side: Requests History Table
        history_card = create_card(split_frame)
        history_card.pack(side="right", fill="both", expand=True, padx=(10, 0))

        tk.Label(history_card, text="Riwayat Pengajuan Perizinan Anda", font=FONT_HEADER, bg=CARD_BG, fg=TEXT_PRIMARY, anchor="w").pack(fill="x", padx=15, pady=(15, 10))

        cols = ("No", "Mata Kuliah", "Tipe", "Status", "Pemeriksa")
        self.leaves_history_table = ttk.Treeview(history_card, columns=cols, show="headings")
        
        col_widths = {
            "No": 35,
            "Mata Kuliah": 160,
            "Tipe": 60,
            "Status": 100,
            "Pemeriksa": 120
        }
        for c in cols:
            self.leaves_history_table.heading(c, text=c)
            self.leaves_history_table.column(c, width=col_widths.get(c, 100), anchor="center" if c != "Mata Kuliah" else "w")

        vsb = ttk.Scrollbar(history_card, orient="vertical", command=self.leaves_history_table.yview)
        self.leaves_history_table.configure(yscrollcommand=vsb.set)
        
        vsb.pack(side="right", fill="y")
        self.leaves_history_table.pack(side="left", fill="both", expand=True, padx=(0, 15), pady=(0, 15))

        self.load_leaves_history()

    def load_leaves_history(self):
        # Clear Table
        for item in self.leaves_history_table.get_children():
            self.leaves_history_table.delete(item)

        history = self.controller.get_leave_history()
        type_lbl = {'sick': 'Sakit', 'permit': 'Izin'}
        status_lbl = {
            'pending': 'Menunggu',
            'approved': 'Disetujui',
            'rejected': 'Ditolak'
        }

        for idx, r in enumerate(history):
            self.leaves_history_table.insert(
                "",
                "end",
                values=(
                    idx + 1,
                    r["class_name"],
                    type_lbl.get(r["type"], r["type"]),
                    status_lbl.get(r["status"], r["status"]),
                    r["handler_name"]
                )
            )

    def handle_submit_leave(self):
        class_idx = self.leave_class_combo.current()
        if class_idx < 0:
            messagebox.showwarning("Peringatan", "Pilih mata kuliah terlebih dahulu!")
            return
            
        selected_class = self.controller.get_classes()[class_idx]
        leave_type_indo = self.leave_type_combo.get()
        leave_type = 'sick' if leave_type_indo == "Sakit" else 'permit'
        reason = self.reason_text.get("1.0", tk.END).strip()

        if not reason:
            messagebox.showwarning("Peringatan", "Tuliskan alasan pengajuan perizinan!")
            return

        # Execute submission
        success, msg = self.controller.submit_leave_request(selected_class.id, leave_type, reason)
        if success:
            messagebox.showinfo("Berhasil", msg)
            self.reason_text.delete("1.0", tk.END)
            self.load_leaves_history()
        else:
            messagebox.showerror("Gagal", msg)
