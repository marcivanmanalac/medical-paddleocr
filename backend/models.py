from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class Role(str, Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    NURSE = "nurse"
    PATIENT = "patient"

class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Role

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    hashed_password: str

class UserResponse(UserBase):
    id: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class MedicalDocumentStatus(str, Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class MedicalDocument(BaseModel):
    id: Optional[str] = None
    patient_username: str
    uploaded_by: str
    filename: str
    filepath: str
    upload_date: datetime = Field(default_factory=datetime.utcnow)
    status: MedicalDocumentStatus = MedicalDocumentStatus.PROCESSING
    extracted_text: Optional[str] = None

class Report(BaseModel):
    id: Optional[str] = None
    document_id: str
    patient_username: str
    created_by: str
    creation_date: datetime = Field(default_factory=datetime.utcnow)
    content: str
