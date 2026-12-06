from pydantic import BaseModel, Field, ConfigDict

class LeadQualification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_qualified : bool
    score : int = Field(ge=0,le=100)
    reasoning : str
    strengths : list[str]
    weaknesses : list[str]


class LeadQualificationRequest(BaseModel):
    icp : str = Field(min_length=10)

class LeadQualificationResponse(BaseModel):
    lead_id : int
    qualification : LeadQualification

class OutreachEmail(BaseModel):
    model_config=ConfigDict(extra="forbid")

    subject : str
    body : str

class OutreachEmailRequest(BaseModel):
    product_description : str = Field(min_length=10)
    value_proposition : str = Field(min_length=10)

class OutreachEmailResponse(BaseModel):
    lead_id : int
    email : OutreachEmail


