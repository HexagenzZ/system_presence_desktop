from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

@dataclass
class User:
    id: Optional[int]
    username: str
    password_hash: str
    full_name: str
    email: str
    role: str  # 'dosen', 'mahasiswa', or 'admin'
    nim_nip: str
    created_at: Optional[datetime] = None

@dataclass
class Class:
    id: Optional[int]
    name: str
    lecturer_id: Optional[int]
    code: str

@dataclass
class Session:
    id: Optional[int]
    class_id: int
    otp_code: str
    created_at: Optional[datetime]
    expires_at: datetime
    status: str  # 'active' or 'expired'

@dataclass
class Attendance:
    id: Optional[int]
    session_id: int
    student_id: int
    checkin_time: Optional[datetime]
    status: str  # 'present', 'sick', 'permit', 'absent'
    notes: Optional[str] = None

@dataclass
class LeaveRequest:
    id: Optional[int]
    student_id: int
    class_id: int
    request_date: date
    type: str  # 'sick' or 'permit'
    reason: str
    status: str  # 'pending', 'approved', 'rejected'
    handled_by: Optional[int] = None
    handled_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
