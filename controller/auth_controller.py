import bcrypt
from model.repositories import UserRepository
from model.entities import User
from typing import Tuple, Optional

class AuthController:
    @staticmethod
    def authenticate(username: str, password: str) -> Tuple[Optional[User], str]:
        """
        Verifies credentials against the UserRepository.
        Returns a tuple: (User object if successful else None, error message string).
        """
        if not username or not password:
            return None, "Silakan isi seluruh field"
            
        user = UserRepository.find_by_username(username)
        if not user:
            return None, "Data tidak ditemukan"
            
        # Standard bcrypt password verification
        try:
            password_bytes = password.encode('utf-8')
            hashed_bytes = user.password_hash.encode('utf-8')
            if bcrypt.checkpw(password_bytes, hashed_bytes):
                return user, ""
        except Exception as e:
            print(f"Bcrypt verification failed: {e}")
            return None, "Terjadi kesalahan internal sistem"
            
        return None, "Username atau Password salah"
