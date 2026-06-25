import os
import sys
import tkinter as tk
from tkinter import messagebox
from model.database import Database
from view.main_window import MainWindow

def check_db_initialized():
    """
    Checks if database connection is available and tables are present.
    If database exists but table structure is missing, automatically initializes it.
    """
    conn = None
    try:
        conn = Database.get_connection()
        with conn.cursor() as cur:
            # Query pg_tables to check if users table exists
            cur.execute(
                "SELECT EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'users')"
            )
            exists = cur.fetchone()[0]
            if not exists:
                print("Tabel database tidak ditemukan. Melakukan inisialisasi schema...")
                Database.init_db()
            else:
                print("Database terhubung & terverifikasi. Menjalankan pemeriksaan migrasi...")
                try:
                    # Drop constraint if exists and recreate it to allow 'admin'
                    cur.execute("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_role_check;")
                    cur.execute("ALTER TABLE users ADD CONSTRAINT users_role_check CHECK (role IN ('dosen', 'mahasiswa', 'admin'));")
                    
                    # Seed admin user if not exists
                    cur.execute(
                        "INSERT INTO users (username, password_hash, full_name, email, role, nim_nip) "
                        "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (username) DO NOTHING;",
                        ('admin', '$2b$12$yY4GTVY7AyJrZwo0k0xOT./U67Nvp5HoMjiGGDFumTCAgMyBOPmyu', 'Admin Aplikasi', 'admin@univ.ac.id', 'admin', 'admin')
                    )
                    
                    # Delete only the old default pre-seeded users to clean up old seeds
                    cur.execute("DELETE FROM users WHERE username IN ('dosen1', 'mahasiswa1', 'mahasiswa2');")
                    conn.commit()
                    print("Migrasi database & pembersihan user bawaan lama berhasil diverifikasi.")
                except Exception as migration_err:
                    conn.rollback()
                    print(f"Gagal melakukan migrasi database: {migration_err}")
                    raise migration_err
                print("Aplikasi siap dijalankan.")
    except Exception as e:
        print(f"Database connection error: {e}")
        print("\n=======================================================")
        print("PENTING: Gagal terhubung ke database PostgreSQL!")
        print("Pastikan PostgreSQL Anda aktif dan informasi di .env sudah benar.")
        print("Gunakan perintah berikut untuk menyalakan database docker:")
        print("  docker compose up -d")
        print("=======================================================\n")
        
        # Show graphic error popup
        root = tk.Tk()
        root.withdraw()  # hide main window stub
        messagebox.showerror(
            "Database Connection Error",
            "Gagal menghubungkan ke database PostgreSQL!\n\n"
            "Pastikan server database Anda aktif.\n"
            "Tips: Jalankan 'docker compose up -d' di terminal untuk menyalakan server lokal."
        )
        sys.exit(1)
    finally:
        if conn:
            conn.close()

def main():
    check_db_initialized()
    app = MainWindow()
    app.mainloop()

if __name__ == "__main__":
    main()
