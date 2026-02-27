import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
import secrets
import string

from models import MedicalDocument, MedicalDocumentStatus, UserInDB, Role
from database import db
from .auth import require_medical_staff, get_current_active_user, get_user_from_db
from ocr import extract_text_from_image
from .auth_utils import get_password_hash

router = APIRouter(tags=["documents"])

# File storage
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "uploads")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/upload")
async def upload_document(
    patient_username: str = Form(...),
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(require_medical_staff)
):
    # Ensure patient exists
    patient = await get_user_from_db(patient_username)
    if not patient:
        # generate random password
        alphabet = string.ascii_letters + string.digits
        password = ''.join(secrets.choice(alphabet) for i in range(12))
        hashed_password = get_password_hash(password)
        
        user_db = UserInDB(
            username=patient_username,
            role=Role.PATIENT,
            hashed_password=hashed_password
        )
        await db.users.insert_one(user_db.model_dump())
        patient = user_db
    elif patient.role != Role.PATIENT:
        raise HTTPException(status_code=400, detail="Username exists but is not a patient")
        
    file_id = str(uuid.uuid4())
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{file_id}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    doc = MedicalDocument(
        id=file_id,
        patient_username=patient_username,
        uploaded_by=current_user.username,
        filename=file.filename,
        filepath=filepath,
    )
    
    await db.documents.insert_one(doc.model_dump(by_alias=True))
    
    # Run OCR asynchronously in real app, but here we do it simply
    try:
        text = extract_text_from_image(filepath)
        await db.documents.update_one(
            {"id": file_id},
            {"$set": {"status": MedicalDocumentStatus.COMPLETED, "extracted_text": text}}
        )
        return {"id": file_id, "status": "completed", "extracted_text": text}
    except Exception as e:
        await db.documents.update_one(
            {"id": file_id},
            {"$set": {"status": MedicalDocumentStatus.FAILED}}
        )
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def get_documents(patient_username: str = None, current_user: UserInDB = Depends(get_current_active_user)):
    query = {}
    if current_user.role == Role.PATIENT:
        query["patient_username"] = current_user.username
    elif patient_username:
        query["patient_username"] = patient_username
        
    docs = await db.documents.find(query).to_list(100)
    # Exclude _id
    for doc in docs:
        doc.pop("_id", None)
    return docs
