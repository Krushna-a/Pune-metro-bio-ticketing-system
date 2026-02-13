from fastapi import APIRouter, UploadFile, File, HTTPException
from services.verification_service import VerificationService
from utils.face_recognition_util import FaceRecognitionUtil

router = APIRouter()
verification_service = VerificationService()
face_util = FaceRecognitionUtil()

@router.post("/verify-entry")
async def verify_entry(face_image: UploadFile = File(...)):
    """Verify passenger at entry gate"""
    try:
        image_data = await face_image.read()
        result = await verification_service.verify_entry(image_data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")

@router.post("/verify-exit")
async def verify_exit(face_image: UploadFile = File(...)):
    """Verify passenger at exit gate and complete journey"""
    try:
        image_data = await face_image.read()
        result = await verification_service.verify_exit(image_data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")

@router.post("/detect-faces")
async def detect_faces(face_image: UploadFile = File(...)):
    """Detect all faces in the image and return their positions"""
    try:
        image_data = await face_image.read()
        result = face_util.detect_multiple_faces_info(image_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Face detection failed: {str(e)}")
