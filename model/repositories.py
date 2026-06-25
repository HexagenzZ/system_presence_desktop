from typing import List, Optional, Dict, Any
from datetime import datetime, date
from model.database import Database
from model.entities import User, Class, Session, Attendance, LeaveRequest

class UserRepository:
    @staticmethod
    def find_by_username(username: str) -> Optional[User]:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, username, password_hash, full_name, email, role, nim_nip, created_at FROM users WHERE username = %s",
                    (username,)
                )
                row = cur.fetchone()
                if row:
                    return User(id=row[0], username=row[1], password_hash=row[2], full_name=row[3], email=row[4], role=row[5], nim_nip=row[6], created_at=row[7])
            return None
        finally:
            conn.close()

    @staticmethod
    def find_by_id(user_id: int) -> Optional[User]:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, username, password_hash, full_name, email, role, nim_nip, created_at FROM users WHERE id = %s",
                    (user_id,)
                )
                row = cur.fetchone()
                if row:
                    return User(id=row[0], username=row[1], password_hash=row[2], full_name=row[3], email=row[4], role=row[5], nim_nip=row[6], created_at=row[7])
            return None
        finally:
            conn.close()

    @staticmethod
    def create(user: User) -> User:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO users (username, password_hash, full_name, email, role, nim_nip) 
                       VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, created_at""",
                    (user.username, user.password_hash, user.full_name, user.email, user.role, user.nim_nip)
                )
                row = cur.fetchone()
                if row:
                    user.id = row[0]
                    user.created_at = row[1]
            conn.commit()
            return user
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def username_exists(username: str) -> bool:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT EXISTS(SELECT 1 FROM users WHERE username = %s)", (username,))
                return cur.fetchone()[0]
        finally:
            conn.close()

    @staticmethod
    def email_exists(email: str) -> bool:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT EXISTS(SELECT 1 FROM users WHERE email = %s)", (email,))
                return cur.fetchone()[0]
        finally:
            conn.close()

    @staticmethod
    def nim_nip_exists(nim_nip: str) -> bool:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT EXISTS(SELECT 1 FROM users WHERE nim_nip = %s)", (nim_nip,))
                return cur.fetchone()[0]
        finally:
            conn.close()

    @staticmethod
    def find_all_users() -> List[User]:
        conn = Database.get_connection()
        users = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, username, password_hash, full_name, email, role, nim_nip, created_at "
                    "FROM users "
                    "WHERE role IN ('dosen', 'mahasiswa') "
                    "ORDER BY created_at DESC"
                )
                for row in cur.fetchall():
                    users.append(User(id=row[0], username=row[1], password_hash=row[2], full_name=row[3], email=row[4], role=row[5], nim_nip=row[6], created_at=row[7]))
            return users
        finally:
            conn.close()



class ClassRepository:
    @staticmethod
    def find_by_lecturer_id(lecturer_id: int) -> List[Class]:
        conn = Database.get_connection()
        classes = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, lecturer_id, code FROM classes WHERE lecturer_id = %s ORDER BY name ASC",
                    (lecturer_id,)
                )
                for row in cur.fetchall():
                    classes.append(Class(id=row[0], name=row[1], lecturer_id=row[2], code=row[3]))
            return classes
        finally:
            conn.close()

    @staticmethod
    def find_all() -> List[Class]:
        conn = Database.get_connection()
        classes = []
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id, name, lecturer_id, code FROM classes ORDER BY name ASC")
                for row in cur.fetchall():
                    classes.append(Class(id=row[0], name=row[1], lecturer_id=row[2], code=row[3]))
            return classes
        finally:
            conn.close()

    @staticmethod
    def assign_lecturer(class_id: int, lecturer_id: int) -> None:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE classes SET lecturer_id = %s WHERE id = %s",
                    (lecturer_id, class_id)
                )
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()


class SessionRepository:
    @staticmethod
    def create(session: Session) -> Session:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO sessions (class_id, otp_code, expires_at, status) 
                       VALUES (%s, %s, %s, %s) RETURNING id, created_at""",
                    (session.class_id, session.otp_code, session.expires_at, session.status)
                )
                row = cur.fetchone()
                if row:
                    session.id = row[0]
                    session.created_at = row[1]
                    
                    # Pre-populate attendances for all students as 'absent'
                    cur.execute(
                        """INSERT INTO attendances (session_id, student_id, status, notes)
                           SELECT %s, id, 'absent', 'Sesi baru dibuka. Belum melakukan presensi.'
                           FROM users
                           WHERE role = 'mahasiswa'""",
                        (session.id,)
                    )
            conn.commit()
            return session
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def find_by_otp(otp_code: str) -> Optional[Session]:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, class_id, otp_code, created_at, expires_at, status FROM sessions WHERE otp_code = %s AND status = 'active'",
                    (otp_code,)
                )
                row = cur.fetchone()
                if row:
                    return Session(id=row[0], class_id=row[1], otp_code=row[2], created_at=row[3], expires_at=row[4], status=row[5])
            return None
        finally:
            conn.close()

    @staticmethod
    def update_status(session_id: int, status: str):
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("UPDATE sessions SET status = %s WHERE id = %s", (status, session_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def clean_expired_sessions():
        """Auto expires sessions that pass expires_at."""
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("UPDATE sessions SET status = 'expired' WHERE expires_at < NOW() AND status = 'active'")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()


class AttendanceRepository:
    @staticmethod
    def create(attendance: Attendance) -> Attendance:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO attendances (session_id, student_id, checkin_time, status, notes) 
                       VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                    (attendance.session_id, attendance.student_id, attendance.checkin_time, attendance.status, attendance.notes)
                )
                row = cur.fetchone()
                if row:
                    attendance.id = row[0]
            conn.commit()
            return attendance
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def update_attendance(attendance_id: int, status: str, checkin_time: datetime, notes: str) -> None:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE attendances 
                       SET status = %s, checkin_time = %s, notes = %s 
                       WHERE id = %s""",
                    (status, checkin_time, notes, attendance_id)
                )
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def find_by_session_and_student(session_id: int, student_id: int) -> Optional[Attendance]:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, session_id, student_id, checkin_time, status, notes FROM attendances WHERE session_id = %s AND student_id = %s",
                    (session_id, student_id)
                )
                row = cur.fetchone()
                if row:
                    return Attendance(id=row[0], session_id=row[1], student_id=row[2], checkin_time=row[3], status=row[4], notes=row[5])
            return None
        finally:
            conn.close()

    @staticmethod
    def find_by_session(session_id: int) -> List[Dict[str, Any]]:
        conn = Database.get_connection()
        records = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT a.id, u.full_name, u.nim_nip, a.checkin_time, a.status, a.notes 
                       FROM attendances a 
                       JOIN users u ON a.student_id = u.id 
                       WHERE a.session_id = %s 
                       ORDER BY u.full_name ASC""",
                    (session_id,)
                )
                for row in cur.fetchall():
                    records.append({
                        "attendance_id": row[0],
                        "student_name": row[1],
                        "nim": row[2],
                        "checkin_time": row[3],
                        "status": row[4],
                        "notes": row[5]
                    })
            return records
        finally:
            conn.close()

    @staticmethod
    def find_by_student(student_id: int) -> List[Dict[str, Any]]:
        conn = Database.get_connection()
        records = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT a.id, c.name, s.created_at, a.checkin_time, a.status, a.notes 
                       FROM attendances a 
                       JOIN sessions s ON a.session_id = s.id 
                       JOIN classes c ON s.class_id = c.id 
                       WHERE a.student_id = %s 
                       ORDER BY s.created_at DESC""",
                    (student_id,)
                )
                for row in cur.fetchall():
                    records.append({
                        "attendance_id": row[0],
                        "class_name": row[1],
                        "session_date": row[2],
                        "checkin_time": row[3],
                        "status": row[4],
                        "notes": row[5]
                    })
            return records
        finally:
            conn.close()

    @staticmethod
    def get_attendance_stats_by_lecturer(lecturer_id: int) -> List[Dict[str, Any]]:
        """Calculates percentage attendance for each class taught by lecturer."""
        conn = Database.get_connection()
        stats = []
        try:
            with conn.cursor() as cur:
                # Query logic: Group attendances by class name
                cur.execute(
                    """SELECT c.name, 
                              COUNT(a.id) FILTER (WHERE a.status = 'present') as present_count,
                              COUNT(a.id) as total_count
                       FROM classes c
                       LEFT JOIN sessions s ON c.id = s.class_id
                       LEFT JOIN attendances a ON s.id = a.session_id
                       WHERE c.lecturer_id = %s
                       GROUP BY c.id, c.name""",
                    (lecturer_id,)
                )
                for row in cur.fetchall():
                    present = row[1]
                    total = row[2]
                    percentage = (present / total * 100) if total > 0 else 0.0
                    stats.append({
                        "class_name": row[0],
                        "present": present,
                        "total": total,
                        "percentage": round(percentage, 1)
                    })
            return stats
        finally:
            conn.close()


class LeaveRequestRepository:
    @staticmethod
    def create(request: LeaveRequest) -> LeaveRequest:
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO leave_requests (student_id, class_id, request_date, type, reason, status) 
                       VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, created_at""",
                    (request.student_id, request.class_id, request.request_date, request.type, request.reason, request.status)
                )
                row = cur.fetchone()
                if row:
                    request.id = row[0]
                    request.created_at = row[1]
            conn.commit()
            return request
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def find_pending_by_lecturer(lecturer_id: int) -> List[Dict[str, Any]]:
        conn = Database.get_connection()
        records = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT lr.id, u.full_name, u.nim_nip, c.name, lr.type, lr.reason, lr.request_date, lr.class_id, lr.student_id
                       FROM leave_requests lr
                       JOIN users u ON lr.student_id = u.id
                       JOIN classes c ON lr.class_id = c.id
                       WHERE c.lecturer_id = %s AND lr.status = 'pending'
                       ORDER BY lr.created_at DESC""",
                    (lecturer_id,)
                )
                for row in cur.fetchall():
                    records.append({
                        "id": row[0],
                        "student_name": row[1],
                        "nim": row[2],
                        "class_name": row[3],
                        "type": row[4],
                        "reason": row[5],
                        "request_date": row[6],
                        "class_id": row[7],
                        "student_id": row[8]
                    })
            return records
        finally:
            conn.close()

    @staticmethod
    def handle_request(request_id: int, status: str, lecturer_id: int) -> bool:
        """
        Approves or rejects a leave request. If approved, creates/updates attendance status to 'sick' or 'permit'
        for the active session of that class.
        """
        conn = Database.get_connection()
        try:
            with conn.cursor() as cur:
                # 1. Update Leave Request Status
                cur.execute(
                    """UPDATE leave_requests 
                       SET status = %s, handled_by = %s, handled_at = NOW() 
                       WHERE id = %s 
                       RETURNING student_id, class_id, type""",
                    (status, lecturer_id, request_id)
                )
                row = cur.fetchone()
                if not row:
                    conn.rollback()
                    return False
                
                student_id, class_id, leave_type = row[0], row[1], row[2]
                
                # 2. If approved, automatically update or insert attendance for any active session of this class
                if status == 'approved':
                    # Find active session
                    cur.execute(
                        "SELECT id FROM sessions WHERE class_id = %s AND status = 'active' ORDER BY created_at DESC LIMIT 1",
                        (class_id,)
                    )
                    session_row = cur.fetchone()
                    if session_row:
                        session_id = session_row[0]
                        # Check if attendance already exists
                        cur.execute(
                            "SELECT id FROM attendances WHERE session_id = %s AND student_id = %s",
                            (session_id, student_id)
                        )
                        att_row = cur.fetchone()
                        
                        status_mapping = 'sick' if leave_type == 'sick' else 'permit'
                        notes = f"Approved leave request: {leave_type}"
                        
                        if att_row:
                            # Update existing
                            cur.execute(
                                "UPDATE attendances SET status = %s, notes = %s WHERE id = %s",
                                (status_mapping, notes, att_row[0])
                            )
                        else:
                            # Insert new
                            cur.execute(
                                "INSERT INTO attendances (session_id, student_id, status, notes) VALUES (%s, %s, %s, %s)",
                                (session_id, student_id, status_mapping, notes)
                            )
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print(f"Error handling leave request: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def find_by_student(student_id: int) -> List[Dict[str, Any]]:
        conn = Database.get_connection()
        records = []
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT lr.id, c.name, lr.request_date, lr.type, lr.reason, lr.status, u.full_name 
                       FROM leave_requests lr 
                       JOIN classes c ON lr.class_id = c.id 
                       LEFT JOIN users u ON lr.handled_by = u.id 
                       WHERE lr.student_id = %s 
                       ORDER BY lr.created_at DESC""",
                    (student_id,)
                )
                for row in cur.fetchall():
                    records.append({
                        "id": row[0],
                        "class_name": row[1],
                        "request_date": row[2],
                        "type": row[3],
                        "reason": row[4],
                        "status": row[5],
                        "handler_name": row[6] or "-"
                    })
            return records
        finally:
            conn.close()
