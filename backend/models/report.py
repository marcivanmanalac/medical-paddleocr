from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class Report(BaseModel):
    id: Optional[str] = None
    document_id: str
    patient_username: str
    created_by: str
    creation_date: datetime = Field(default_factory=datetime.utcnow)
    content: str
