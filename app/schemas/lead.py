from pydantic import BaseModel, EmailStr, ConfigDict

class LeadCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    full_name : str
    email : EmailStr
    company : str

    job_title : str | None = None
    industry :str | None = None
    company_size : str | None = None
    location : str | None = None
    website : str | None = None 

