from datetime import datetime
from model.entities import Attendance, LeaveRequest
from model.repositories import SessionRepository, AttendanceRepository, LeaveRequestRepository, ClassRepository
from typing import List, Dict, Any, Tuple

class StudentController:
    def __init__(self, student_id: int):
        self.student_id = student_id

    def check_in(self, otp_code: str) -> Tuple[bool, str]:
        """
        Validates the OTP code, verifies if an active session exists,
        and records the student as 'present'.
        """
        # Ensure all expired sessions are set to 'expired'
        SessionRepository.clean_expired_sessions()
        
        session = SessionRepository.find_by_otp(otp_code)
        if not session:
            return False, "Kode OTP salah, tidak aktif, atau sudah kedaluwarsa!"
            
        # Check for existing attendance record (which is pre-populated as 'absent' on session creation)
        existing = AttendanceRepository.find_by_session_and_student(session.id, self.student_id)
        if existing and existing.status in ['present', 'sick', 'permit']:
            status_indo = {
                'present': 'Hadir',
                'sick': 'Sakit',
                'permit': 'Izin'
            }.get(existing.status, existing.status)
            return False, f"Anda sudah terdaftar melakukan presensi untuk sesi ini (Status: {status_indo})."
            
        try:
            if existing:
                # Update existing pre-populated 'absent' record to 'present'
                AttendanceRepository.update_attendance(
                    existing.id,
                    "present",
                    datetime.now(),
                    "Hadir tepat waktu via Desktop Client."
                )
                return True, "Presensi berhasil tercatat! Anda dinyatakan Hadir."
            else:
                # Fallback: Create new Attendance record if none existed
                attendance = Attendance(
                    id=None,
                    session_id=session.id,
                    student_id=self.student_id,
                    checkin_time=datetime.now(),
                    status="present",
                    notes="Hadir tepat waktu via Desktop Client."
                )
                AttendanceRepository.create(attendance)
                return True, "Presensi berhasil tercatat! Anda dinyatakan Hadir."
        except Exception as e:
            return False, f"Terjadi kesalahan saat menyimpan presensi: {e}"

    def submit_leave_request(self, class_id: int, leave_type: str, reason: str) -> Tuple[bool, str]:
        """
        Submits a permit/sick request for approval by the lecturer of the specified class.
        """
        if not reason.strip():
            return False, "Alasan tidak boleh kosong!"
            
        request = LeaveRequest(
            id=None,
            student_id=self.student_id,
            class_id=class_id,
            request_date=datetime.now().date(),
            type=leave_type,
            reason=reason,
            status="pending"
        )
        try:
            LeaveRequestRepository.create(request)
            return True, "Surat permohonan izin berhasil diajukan! Menunggu persetujuan Dosen."
        except Exception as e:
            return False, f"Gagal mengajukan izin: {e}"

    def get_classes(self) -> List[Any]:
        """Returns all classes available for selection."""
        return ClassRepository.find_all()

    def get_attendance_history(self) -> List[Dict[str, Any]]:
        """Returns the logged-in student's history of attendance records."""
        return AttendanceRepository.find_by_student(self.student_id)

    def get_leave_history(self) -> List[Dict[str, Any]]:
        """Returns history of leave/permit applications made by the student."""
        return LeaveRequestRepository.find_by_student(self.student_id)
