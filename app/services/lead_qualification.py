from app.models.lead import Lead
from app.core.ai import qualify_lead, generate_outreach_email

from app.services.ai_cache_service import (
    generate_hash_key,
    get_cached_response,
    save_cached_entry
)

from sqlalchemy.orm import Session
from app.schemas.ai import LeadQualification, OutreachEmail

def qualify_existing_lead(db : Session, lead : Lead, icp : str):

    lead_data = {
        "full_name" : lead.full_name,
        "email": lead.email,
        "company": lead.company,
        "job_title": lead.job_title,
        "industry": lead.industry,
        "company_size": lead.company_size,
        "location": lead.location,
        "website": lead.website
    }

    cache_key = generate_hash_key({
        "operation" : "qualification",
        "model" : "gpt-oss-20b",
        "lead" : lead_data,
        "icp" : icp,
        "prompt_version" : "qualification_v1"
    })

    cached_response = get_cached_response(db, cache_key)

    if cached_response is not None:
        return LeadQualification.model_validate(cached_response)

    result = qualify_lead(lead_data, icp)

    save_cached_entry(
        db,
        cache_key,
        "qualification",
        result.model_dump()
    )

    return result

def generate_lead_email(
    db : Session,
    lead : Lead,
    product_description : str,
    value_proposition : str
):
    lead_data = {
        "full_name" : lead.full_name,
        "email": lead.email,
        "company": lead.company,
        "job_title": lead.job_title,
        "industry": lead.industry,
        "company_size": lead.company_size,
        "location": lead.location,
        "website": lead.website
    }

    cache_key = generate_hash_key({
        "operation" : "outreach",
        "model" : "gpt-oss-20b",
        "lead" : lead_data,
        "product_description" : product_description,
        "value_proposition" : value_proposition,
        "prompt_version" : "outreach_v1"
    })

    cached_response = get_cached_response(db, cache_key)

    if cached_response is not None:
        return OutreachEmail.model_validate(cached_response)

    result = generate_outreach_email(
        lead_data,
        product_description,
        value_proposition
    )

    save_cached_entry(
        db,
        cache_key,
        "outreach",
        result.model_dump()
    )

    return result
