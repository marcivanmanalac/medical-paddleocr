from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum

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
