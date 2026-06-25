import random
import string
from datetime import datetime, timedelta
from model.entities import Session
from model.repositories import ClassRepository, SessionRepository, AttendanceRepository, LeaveRequestRepository
from typing import List, Dict, Any

class LecturerController:
    def __init__(self, lecturer_id: int):
        self.lecturer_id = lecturer_id

    def get_classes(self) -> List[Any]:
        """Returns list of classes assigned to the lecturer."""
        return ClassRepository.find_by_lecturer_id(self.lecturer_id)

    def generate_presence_session(self, class_id: int, duration_minutes: int, session_type: str = "otp") -> Session:
        """
        Generates a unique 6-digit OTP code or manual label and registers an active presence tracking session.
        """
        # Clean up any existing active sessions that might have expired
        SessionRepository.clean_expired_sessions()
        
        if session_type == "manual":
            otp = "MANUAL"
            expires_at = datetime.now()
            status = "expired"
        else:
            # Generate 6-digit numeric OTP code
            otp = "".join(random.choices(string.digits, k=6))
            expires_at = datetime.now() + timedelta(minutes=duration_minutes)
            status = "active"
        
        session = Session(
            id=None,
            class_id=class_id,
            otp_code=otp,
            created_at=None,
            expires_at=expires_at,
            status=status
        )
        return SessionRepository.create(session)

    def get_attendance_records(self, session_id: int) -> List[Dict[str, Any]]:
        """Returns students presence status for a given session."""
        return AttendanceRepository.find_by_session(session_id)

    def get_attendance_stats(self) -> List[Dict[str, Any]]:
        """Returns visual stats (present vs total) for lecturer classes."""
        return AttendanceRepository.get_attendance_stats_by_lecturer(self.lecturer_id)

    def get_pending_leave_requests(self) -> List[Dict[str, Any]]:
        """Returns incoming permit or sick leave requests from students."""
        return LeaveRequestRepository.find_pending_by_lecturer(self.lecturer_id)

    def handle_leave_request(self, request_id: int, approved: bool) -> bool:
        """Approves or rejects a student's leave request."""
        status = "approved" if approved else "rejected"
        return LeaveRequestRepository.handle_request(request_id, status, self.lecturer_id)
