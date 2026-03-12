"""
Worker model for construction worker profiles and face recognition
"""

from typing import Optional, List, Dict
from sqlalchemy import Column, String, Integer, Text, Float, JSON
from sqlalchemy.orm import relationship

from models.base import Base


class Worker(Base):
    """Worker model for construction worker profiles"""
    
    __tablename__ = "workers"
    
    worker_id = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    national_id = Column(String(20), unique=True, index=True, nullable=False)
    phone_number = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    date_of_birth = Column(String(10), nullable=True)  # YYYY-MM-DD format
    address = Column(Text, nullable=True)
    job_role = Column(String(50), nullable=True)  # e.g., "Electrician", "Carpenter"
    site_id = Column(String(50), nullable=False)  # Construction site identifier
    shift_type = Column(String(20), nullable=True)  # e.g., "Morning", "Evening", "Night"
    employment_status = Column(String(20), default="active")  # active, inactive, terminated
    face_embedding = Column(JSON, nullable=True)  # Face recognition embedding
    face_image_path = Column(String(255), nullable=True)  # Path to face image
    face_confidence = Column(Float, default=0.0)  # Face recognition confidence
    photo_count = Column(Integer, default=0)  # Number of photos for this worker
    
    # Relationships
    user = relationship("User", back_populates="worker_profile", uselist=False)
    attendance_records = relationship("Attendance", back_populates="worker")
    
    def to_dict(self) -> dict:
        """Convert worker to dictionary for API responses"""
        return {
            "id": self.id,
            "worker_id": self.worker_id,
            "full_name": self.full_name,
            "national_id": self.national_id,
            "phone_number": self.phone_number,
            "email": self.email,
            "date_of_birth": self.date_of_birth,
            "address": self.address,
            "job_role": self.job_role,
            "site_id": self.site_id,
            "shift_type": self.shift_type,
            "employment_status": self.employment_status,
            "face_embedding": self.face_embedding,
            "face_image_path": self.face_image_path,
            "face_confidence": self.face_confidence,
            "photo_count": self.photo_count,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    def has_face_data(self) -> bool:
        """Check if worker has face recognition data"""
        return self.face_embedding is not None and len(self.face_embedding) > 0
    
    def update_face_data(self, embedding: List[float], confidence: float, image_path: str):
        """Update face recognition data"""
        self.face_embedding = embedding
        self.face_confidence = confidence
        self.face_image_path = image_path
        self.photo_count += 1