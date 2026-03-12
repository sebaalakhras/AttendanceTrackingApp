"""
User model for authentication and authorization
"""

from typing import Optional
from sqlalchemy import Column, String, Boolean, Enum, Text
from sqlalchemy.orm import relationship
from passlib.context import CryptContext
import enum

from models.base import Base

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserRole(str, enum.Enum):
    """User roles in the system"""
    ADMIN = "admin"
    MANAGER = "manager"
    SECURITY = "security"
    WORKER = "worker"


class User(Base):
    """User model for authentication"""
    
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.WORKER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    phone_number = Column(String(20), nullable=True)
    site_id = Column(String(50), nullable=True)  # Construction site identifier
    
    # Relationships
    worker_profile = relationship("Worker", back_populates="user", uselist=False)
    attendance_records = relationship("Attendance", back_populates="user")
    
    def verify_password(self, password: str) -> bool:
        """Verify password against hashed password"""
        return pwd_context.verify(password, self.hashed_password)
    
    def set_password(self, password: str):
        """Set password and hash it"""
        self.hashed_password = pwd_context.hash(password)
    
    @property
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.role == UserRole.ADMIN
    
    @property
    def is_manager(self) -> bool:
        """Check if user is manager"""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER]
    
    @property
    def is_security(self) -> bool:
        """Check if user is security staff"""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER, UserRole.SECURITY]
    
    def to_dict(self) -> dict:
        """Convert user to dictionary for API responses"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role.value,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "phone_number": self.phone_number,
            "site_id": self.site_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }