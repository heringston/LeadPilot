from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Query

from app.schemas.import_preview import ImportPreviewResponse
from app.services.lead_import import process_csv

from sqlalchemy.orm import Session
from sqlalchemy import insert
from app.db.database import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadCreate

from app.schemas.ai import (
    LeadQualificationRequest,
    LeadQualificationResponse,
    OutreachEmailRequest,
    OutreachEmailResponse
)

from app.services.lead_qualification import qualify_existing_lead, generate_lead_email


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



    lead_rows = [
        lead.model_dump()
        for lead in new_leads
    ]


    if lead_rows:
        db.execute(
            insert(Lead),
            lead_rows
        )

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
        "imported_count" : len(new_leads),
        "skipped_count" : len(leads) - len(new_leads)
    }

@router.get("/")
def get_leads(
    skip : int = Query(default=0, ge=0),
    limit : int = Query(default=10, ge=1,le=100),
    db : Session = Depends(get_db)
):
    return (
        db.query(Lead)
        .order_by(Lead.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

@router.post("/{lead_id}/qualify", response_model=LeadQualificationResponse)
def qualify_lead_endpoint(
    lead_id : int,
    request : LeadQualificationRequest,
    db : Session = Depends(get_db)
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    qualification = qualify_existing_lead(lead, request.icp)

    lead.is_qualified = qualification.is_qualified
    lead.qualification_score = qualification.score
    lead.qualification_reasoning = qualification.reasoning
    lead.qualification_strengths = qualification.strengths
    lead.qualification_weaknesses = qualification.weaknesses

    try:
        db.commit()
        db.refresh(lead)
    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    return LeadQualificationResponse(
        lead_id=lead.id,
        qualification=qualification
    )

@router.post("/{lead_id}/generate-email", response_model=OutreachEmailResponse)
def generate_email_endpoint(
    lead_id : int,
    request : OutreachEmailRequest,
    db : Session = Depends(get_db)
):

    lead = db.query(Lead).filter(Lead.id == lead_id).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    email = generate_lead_email(
                                lead, 
                                request.product_description, 
                                request.value_proposition
                                )

    lead.outreach_email_subject = email.subject
    lead.outreach_email_body = email.body

    try:
        db.commit()
        db.refresh(lead)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save email details"
        )

    return OutreachEmailResponse(
        lead_id=lead.id,
        email=email
    )
