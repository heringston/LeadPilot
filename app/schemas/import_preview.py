from pydantic import BaseModel

from app.schemas.lead import LeadCreate

class InvalidLeadRow(BaseModel):
    row : int
    error : str

class DuplicateLeadRow(BaseModel):
    row : int
    email : str

class ImportPreviewResponse(BaseModel):
    total_rows : int
    valid_count : int
    invalid_count : int
    duplicate_count : int

    valid_leads : list[LeadCreate]
    invalid_rows : list[InvalidLeadRow]
    duplicate_rows : list[DuplicateLeadRow]
