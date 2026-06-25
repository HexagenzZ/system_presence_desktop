import tkinter as tk
from tkinter import messagebox
from view.styles import BG_COLOR, configure_ttk_styles

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("University Presence System")
        self.geometry("1000x680")
        self.minsize(960, 600)
        self.configure(bg=BG_COLOR)
        
        # Configure global styles
        configure_ttk_styles()
        
        # Active session state
        self.current_user = None
        self.current_view = None
        
        # Start at login screen
        self.show_login_view()

    def switch_view(self, view_class, *args, **kwargs):
        """Cleans up the active frame and packs the new view."""
        if self.current_view is not None:
            self.current_view.destroy()
            
        # Create and unpack the new view frame
        self.current_view = view_class(self, *args, **kwargs)
        self.current_view.pack(fill="both", expand=True)

    def show_login_view(self):
        from view.login_view import LoginView
        self.current_user = None
        self.switch_view(LoginView)

    def login_success(self, user):
        """Dispatches authenticated user to their role-specific landing dashboard."""
        self.current_user = user
        if user.role == "dosen":
            self.show_lecturer_dashboard()
        elif user.role == "mahasiswa":
            self.show_student_dashboard()
        elif user.role == "admin":
            self.show_admin_dashboard()
        else:
            messagebox.showerror("Akses Ditolak", f"Role '{user.role}' tidak memiliki otorisasi akses dashboard.")
            self.show_login_view()

    def show_lecturer_dashboard(self):
        from view.lecturer_view import LecturerView
        self.switch_view(LecturerView, self.current_user)

    def show_student_dashboard(self):
        from view.student_view import StudentView
        self.switch_view(StudentView, self.current_user)

    def show_admin_dashboard(self):
        from view.admin_view import AdminView
        self.switch_view(AdminView, self.current_user)

    def logout(self):
        if messagebox.askyesno("Logout", "Apakah Anda yakin ingin keluar dari aplikasi?"):
            self.show_login_view()
