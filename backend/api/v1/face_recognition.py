"""
Face recognition API endpoints
"""

from typing import List, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from core.database import get_database
from core.face_recognition import face_engine
from models.worker import Worker
from models.attendance import Attendance, AttendanceStatus
from api.v1.auth import get_current_user, security
from core.config import settings

router = APIRouter(prefix="/face-recognition", tags=["Face Recognition"])


class FaceRecognitionRequest(BaseModel):
    image_data: str  # Base64 encoded image
    site_id: str
    location_data: Optional[Dict] = None
    device_info: Optional[Dict] = None


class FaceRecognitionResponse(BaseModel):
    success: bool
    faces_detected: int
    recognitions: List[Dict]
    processing_time: float
    timestamp: str


class FaceEnrollmentRequest(BaseModel):
    worker_id: str
    image_data: str  # Base64 encoded image
    confidence_threshold: Optional[float] = None


class FaceEnrollmentResponse(BaseModel):
    success: bool
    worker_id: str
    face_embedding_generated: bool
    confidence: float
    message: str


@router.post("/recognize", response_model=FaceRecognitionResponse)
async def recognize_faces(
    request: FaceRecognitionRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    """Recognize faces in uploaded image"""
    
    # Check if user has permission to perform face recognition
    if not current_user.is_security:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for face recognition"
        )
    
    try:
        # Process the frame
        results = face_engine.process_frame(request.image_data)
        
        # Update attendance records for recognized workers
        for recognition in results.get("recognitions", []):
            if recognition.get("worker_id") and recognition.get("status") == "recognized":
                worker_id = recognition["worker_id"]
                confidence = recognition["confidence"]
                
                # Create attendance record
                attendance = Attendance(
                    worker_id=worker_id,
                    user_id=str(current_user.id),
                    site_id=request.site_id,
                    check_in_time=None,  # Will be set to current time
                    status=AttendanceStatus.PRESENT,
                    face_recognition_confidence=confidence,
                    location_data=request.location_data,
                    device_info=request.device_info
                )
                
                # Set check-in time to current time
                from datetime import datetime
                attendance.check_in_time = datetime.utcnow()
                
                db.add(attendance)
        
        await db.commit()
        
        return FaceRecognitionResponse(**results)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing face recognition: {str(e)}"
        )


@router.post("/enroll", response_model=FaceEnrollmentResponse)
async def enroll_worker_face(
    request: FaceEnrollmentRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    """Enroll worker face for recognition"""
    
    # Check if user has permission to enroll faces
    if not current_user.is_manager:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for face enrollment"
        )
    
    try:
        # Get worker from database
        result = await db.execute(
            "SELECT * FROM workers WHERE worker_id = :worker_id",
            {"worker_id": request.worker_id}
        )
        worker_data = result.fetchone()
        
        if not worker_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Worker not found"
            )
        
        # Generate face embedding
        face_embedding = face_engine.generate_face_embedding(request.image_data)
        
        if face_embedding is None:
            return FaceEnrollmentResponse(
                success=False,
                worker_id=request.worker_id,
                face_embedding_generated=False,
                confidence=0.0,
                message="Could not detect face in image"
            )
        
        # Update worker with face data
        worker = Worker(**dict(worker_data._mapping))
        worker.update_face_data(
            embedding=face_embedding,
            confidence=0.8,  # Default confidence for enrollment
            image_path=f"faces/{worker.worker_id}_{int(datetime.utcnow().timestamp())}.jpg"
        )
        
        # Update in database
        await db.execute(
            """
            UPDATE workers 
            SET face_embedding = :embedding, 
                face_confidence = :confidence,
                face_image_path = :image_path,
                photo_count = :photo_count
            WHERE worker_id = :worker_id
            """,
            {
                "embedding": face_embedding,
                "confidence": 0.8,
                "image_path": worker.face_image_path,
                "photo_count": worker.photo_count,
                "worker_id": request.worker_id
            }
        )
        
        await db.commit()
        
        # Reload known faces
        result = await db.execute("SELECT * FROM workers WHERE face_embedding IS NOT NULL")
        workers_data = result.fetchall()
        
        face_engine.load_known_faces([
            {
                "worker_id": w.worker_id,
                "full_name": w.full_name,
                "face_embedding": w.face_embedding
            }
            for w in workers_data
        ])
        
        return FaceEnrollmentResponse(
            success=True,
            worker_id=request.worker_id,
            face_embedding_generated=True,
            confidence=0.8,
            message="Face enrollment successful"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error enrolling face: {str(e)}"
        )


@router.get("/status")
async def get_face_recognition_status(current_user: dict = Depends(get_current_user)):
    """Get face recognition system status"""
    
    return {
        "status": "active",
        "known_faces_count": len(face_engine.known_face_encodings),
        "confidence_threshold": face_engine.confidence_threshold,
        "face_detection_model": settings.FACE_DETECTION_MODEL,
        "face_recognition_model": settings.FACE_RECOGNITION_MODEL,
        "last_updated": datetime.utcnow().isoformat()
    }


@router.post("/update-threshold")
async def update_confidence_threshold(
    threshold: float,
    current_user: dict = Depends(get_current_user)
):
    """Update face recognition confidence threshold"""
    
    # Check if user has permission to update threshold
    if not current_user.is_manager:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update confidence threshold"
        )
    
    if not (0.0 <= threshold <= 1.0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confidence threshold must be between 0.0 and 1.0"
        )
    
    face_engine.update_confidence_threshold(threshold)
    
    return {
        "success": True,
        "new_threshold": threshold,
        "message": "Confidence threshold updated successfully"
    }


@router.get("/test")
async def test_face_recognition(current_user: dict = Depends(get_current_user)):
    """Test face recognition with sample data"""
    
    # This is a test endpoint that would normally not be exposed
    # In production, you might want to remove or secure this endpoint
    
    return {
        "message": "Face recognition system is working",
        "known_faces": len(face_engine.known_face_encodings),
        "threshold": face_engine.confidence_threshold,
        "test_image_required": True
    }