import bcrypt
import re
from typing import Tuple, List, Any
from model.entities import User
from model.repositories import UserRepository, ClassRepository

class AdminController:
    def get_all_users(self) -> List[User]:
        """Returns list of registered students and lecturers."""
        return UserRepository.find_all_users()

    def get_all_classes(self) -> List[Any]:
        """Returns all classes available in system."""
        return ClassRepository.find_all()

    def register_user(self, username: str, password: str, full_name: str, email: str, role: str, nim_nip: str, selected_class_ids: List[int] = None) -> Tuple[bool, str]:
        """
        Validates data, hashes password using bcrypt, and creates a new user.
        Optionally links classes to dosen/lecturer.
        Returns (success: bool, message: str)
        """
        # Validate empty fields
        if not all([username, password, full_name, email, role, nim_nip]):
            return False, "Seluruh field input wajib diisi."
            
        # Validate role
        if role not in ['dosen', 'mahasiswa']:
            return False, "Role harus dosen atau mahasiswa."

        # Validate username length and characters
        if len(username) < 3:
            return False, "Username minimal terdiri dari 3 karakter."
        if not re.match("^[a-zA-Z0-9_]+$", username):
            return False, "Username hanya boleh mengandung huruf, angka, dan underscore."

        # Validate email format
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return False, "Format email tidak valid."

        # Validate password length
        if len(password) < 6:
            return False, "Password minimal terdiri dari 6 karakter."

        # Validate unique constraints
        try:
            if UserRepository.username_exists(username):
                return False, f"Username '{username}' sudah terdaftar."
                
            if UserRepository.email_exists(email):
                return False, f"Email '{email}' sudah terdaftar."
                
            if UserRepository.nim_nip_exists(nim_nip):
                label = "NIP" if role == "dosen" else "NIM"
                return False, f"{label} '{nim_nip}' sudah terdaftar."
        except Exception as e:
            return False, f"Gagal memvalidasi data: {e}"

        # Hash password with bcrypt
        try:
            password_bytes = password.encode('utf-8')
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
        except Exception as e:
            return False, f"Gagal mengenkripsi password: {e}"

        # Create user object
        new_user = User(
            id=None,
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            email=email,
            role=role,
            nim_nip=nim_nip
        )

        # Save to database
        try:
            created_user = UserRepository.create(new_user)
            
            # Link selected classes if role is dosen
            if role == "dosen" and selected_class_ids:
                for class_id in selected_class_ids:
                    ClassRepository.assign_lecturer(class_id, created_user.id)
                    
            role_label = "Dosen" if role == "dosen" else "Mahasiswa"
            return True, f"{role_label} '{full_name}' berhasil didaftarkan."
        except Exception as e:
            return False, f"Gagal menyimpan user ke database: {e}"
