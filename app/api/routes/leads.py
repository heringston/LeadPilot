from fastapi import APIRouter, File, UploadFile, HTTPException

from app.schemas.import_preview import ImportPreviewResponse
from app.services.lead_import import process_csv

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


