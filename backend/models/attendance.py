"""
Attendance model for tracking worker attendance records
"""

from typing import Optional
from sqlalchemy import Column, String, DateTime, Float, JSON, Boolean
from sqlalchemy.orm import relationship

from models.base import Base


class AttendanceStatus(str):
    """Attendance status enum"""
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"
    EARLY_LEAVE = "early_leave"
    ON_LEAVE = "on_leave"


class Attendance(Base):
    """Attendance model for tracking worker attendance"""
    
    __tablename__ = "attendance"
    
    worker_id = Column(String(50), nullable=False)  # Reference to worker
    user_id = Column(String(50), nullable=True)     # Reference to user (if applicable)
    site_id = Column(String(50), nullable=False)    # Construction site identifier
    check_in_time = Column(DateTime, nullable=False)
    check_out_time = Column(DateTime, nullable=True)
    status = Column(String(20), default=AttendanceStatus.PRESENT, nullable=False)
    face_recognition_confidence = Column(Float, default=0.0)  # Face recognition confidence
    location_data = Column(JSON, nullable=True)     # GPS coordinates and accuracy
    device_info = Column(JSON, nullable=True)       # Device information
    notes = Column(String(500), nullable=True)      # Additional notes
    is_synced = Column(Boolean, default=False)      # Sync status with server
    sync_timestamp = Column(DateTime, nullable=True) # Last sync time
    
    # Relationships
    worker = relationship("Worker", back_populates="attendance_records")
    
    def to_dict(self) -> dict:
        """Convert attendance record to dictionary for API responses"""
        return {
            "id": self.id,
            "worker_id": self.worker_id,
            "user_id": self.user_id,
            "site_id": self.site_id,
            "check_in_time": self.check_in_time.isoformat() if self.check_in_time else None,
            "check_out_time": self.check_out_time.isoformat() if self.check_out_time else None,
            "status": self.status,
            "face_recognition_confidence": self.face_recognition_confidence,
            "location_data": self.location_data,
            "device_info": self.device_info,
            "notes": self.notes,
            "is_synced": self.is_synced,
            "sync_timestamp": self.sync_timestamp.isoformat() if self.sync_timestamp else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    def mark_present(self, confidence: float = 0.0):
        """Mark worker as present"""
        self.status = AttendanceStatus.PRESENT
        self.face_recognition_confidence = confidence
    
    def mark_absent(self):
        """Mark worker as absent"""
        self.status = AttendanceStatus.ABSENT
    
    def mark_late(self, confidence: float = 0.0):
        """Mark worker as late"""
        self.status = AttendanceStatus.LATE
        self.face_recognition_confidence = confidence
    
    def mark_early_leave(self):
        """Mark worker as early leave"""
        self.status = AttendanceStatus.EARLY_LEAVE
    
    def mark_on_leave(self, notes: str = ""):
        """Mark worker as on leave"""
        self.status = AttendanceStatus.ON_LEAVE
        self.notes = notes
    
    def check_out(self):
        """Mark worker as checked out"""
        from datetime import datetime
        self.check_out_time = datetime.utcnow()
    
    @property
    def work_duration(self) -> Optional[float]:
        """Calculate work duration in hours"""
        if self.check_in_time and self.check_out_time:
            duration = self.check_out_time - self.check_in_time
            return duration.total_seconds() / 3600
        return None