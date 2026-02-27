import uuid
from fastapi import APIRouter, Depends

from models import Report, UserInDB, Role
from database import db
from .auth import require_medical_staff, get_current_active_user

router = APIRouter(tags=["reports"])

@router.post("/reports")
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

@router.get("/reports")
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
