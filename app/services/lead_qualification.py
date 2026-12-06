from app.models.lead import Lead
from app.core.ai import qualify_lead, generate_outreach_email

def qualify_existing_lead(lead : Lead, icp : str):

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

    return qualify_lead(lead_data, icp)

def generate_lead_email(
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

    return generate_outreach_email(
        lead_data,
        product_description,
        value_proposition
    )