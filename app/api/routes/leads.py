from fastapi import APIRouter, File, UploadFile, HTTPException, Depends

from app.schemas.import_preview import ImportPreviewResponse
from app.services.lead_import import process_csv

from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadCreate

router = APIRouter(
    prefix = "/api/v1/leads",
    tags = ["Leads"]
)


@router.post("/import/preview" , response_model=ImportPreviewResponse)
async def preview_csv(file : UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed"
        )

    file_content = await file.read()

    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 5 MB"
        )

    try:
        csv_text = file_content.decode("utf-8-sig")

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file encoding.Upload a utf-8 encoded CSV file"
        )

    try:
        valid_leads, invalid_rows, duplicate_rows, total_rows = process_csv(csv_text)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return ImportPreviewResponse(
        total_rows=total_rows,
        valid_count=len(valid_leads),
        invalid_count=len(invalid_rows),
        duplicate_count=len(duplicate_rows),

        valid_leads=valid_leads,
        invalid_rows=invalid_rows,
        duplicate_rows=duplicate_rows
    )


@router.post("/import")
async def import_csv(
    leads : list[LeadCreate],
    db : Session = Depends(get_db)
):
    emails = [lead.email for lead in leads]

    existing_emails = {
        email
        for (email,) in db.query(Lead.email)
        .filter(Lead.email.in_(emails))
        .all()
    }

    new_leads = []
    skipped_emails = set(existing_emails)

    for lead in leads:
        if lead.email in skipped_emails:
            continue

        skipped_emails.add(lead.email)
        new_leads.append(lead)

    db_leads = [
        Lead(**lead.model_dump())
             for lead in new_leads
    ]

    db.add_all(db_leads)

    try:
        db.commit()
    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to import leads"
        )

    return {
        "message" : "Leads imported successfully",
        "total_received" : len(leads),
        "imported_count" : len(db_leads),
        "skipped_count" : len(leads) - len(db_leads)
    }

@router.get("/")
def get_leads(db : Session = Depends(get_db)):

    return db.query(Lead).all()