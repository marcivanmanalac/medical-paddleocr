from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import timedelta
import os
import uuid
import shutil

from auth import create_access_token, get_current_user_token, ACCESS_TOKEN_EXPIRE_MINUTES, verify_password
from models import UserCreate, UserResponse, UserInDB, Token, Role, MedicalDocument, MedicalDocumentStatus, Report
from ocr import extract_text_from_image

app = FastAPI(title="Medical OCR App")

from fastapi.staticfiles import StaticFiles

# Configure CORS for local network access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files from the uploads directory
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# MongoDB setup
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
client = AsyncIOMotorClient(MONGO_URI)
db = client.medical_ocr

# File storage
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "uploads")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

async def get_user_from_db(username: str):
    user_doc = await db.users.find_one({"username": username})
    if user_doc:
        return UserInDB(**user_doc)
    return None

async def get_current_user(token: str = Depends(get_current_user_token)):
    user = await get_user_from_db(token)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

async def get_current_active_user(current_user: UserInDB = Depends(get_current_user)):
    return current_user

async def require_admin(current_user: UserInDB = Depends(get_current_active_user)):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current_user

async def require_medical_staff(current_user: UserInDB = Depends(get_current_active_user)):
    if current_user.role not in [Role.ADMIN, Role.DOCTOR, Role.NURSE]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Medical staff access required")
    return current_user

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    from auth import verify_password
    user = await get_user_from_db(form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/register", response_model=UserResponse)
async def register_user(user_in: UserCreate):
    from auth import get_password_hash
    # Check if user already exists
    existing_user = await get_user_from_db(user_in.username)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="The user with this username already exists in the system.",
        )
    
    hashed_password = get_password_hash(user_in.password)
    user_db = UserInDB(
        **user_in.model_dump(exclude={"password"}),
        hashed_password=hashed_password
    )
    
    await db.users.insert_one(user_db.model_dump())
    
    return UserResponse(
        id=user_db.username,
        username=user_db.username,
        email=user_db.email,
        full_name=user_db.full_name,
        role=user_db.role
    )

@app.get("/users/me", response_model=UserResponse)
async def read_users_me(current_user: UserInDB = Depends(get_current_active_user)):
    user_resp = UserResponse(
        id=current_user.username,
        username=current_user.username,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role
    )
    return user_resp

@app.post("/upload")
async def upload_document(
    patient_username: str = Form(...),
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(require_medical_staff)
):
    # Ensure patient exists
    patient = await get_user_from_db(patient_username)
    if not patient or patient.role != Role.PATIENT:
        raise HTTPException(status_code=400, detail="Invalid patient username")
        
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

@app.get("/documents")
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

@app.post("/reports")
async def create_report(report: dict, current_user: UserInDB = Depends(require_medical_staff)):
    report_id = str(uuid.uuid4())
    new_report = Report(
        id=report_id,
        document_id=report.get("document_id", ""),
        patient_username=report.get("patient_username", ""),
        created_by=current_user.username,
        content=report.get("content", "")
    )
    await db.reports.insert_one(new_report.model_dump(by_alias=True))
    return new_report

@app.get("/reports")
async def get_reports(patient_username: str = None, current_user: UserInDB = Depends(get_current_active_user)):
    query = {}
    if current_user.role == Role.PATIENT:
        query["patient_username"] = current_user.username
    elif patient_username:
        query["patient_username"] = patient_username
        
    reports = await db.reports.find(query).to_list(100)
    for report in reports:
        report.pop("_id", None)
    return reports
