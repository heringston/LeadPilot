from groq import Groq

from app.db.database import settings
from app.schemas.ai import LeadQualification, OutreachEmail

client = Groq(
    api_key=settings.groq_api_key
)

def test_ai_connection():
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",

        messages=[
            {
                "role" : "user",
                "content" : "Reply with exactly : LeadPilot AI is ready !"
            }
        ]
    )

    return response.choices[0].message.content


def qualify_lead(lead : dict, icp : str):

    response = client.chat.completions.create(

        model="openai/gpt-oss-20b",
        messages=[
            {
                "role" : "system",
                "content" : f"""
                            You are an expert B2B lead qualification assistant.

                            Evaluate the lead against this Ideal Customer Profile (ICP):

                            {icp}

                            Evaluate the lead carefully using only the information provided.

                            Do not assume missing information or invent facts.
                            
                            Treat missing information as uncertainty and reflect it in the score.
                            
                            Assign a score between 0 and 100 based on ICP alignment and available evidence.
                            
                            Explain your reasoning.
                            Identify strengths and weaknesses.
                            
                            A high score should require strong evidence, not just an apparent match.                            
                            """
            },
            {
                "role" : "user",
                "content" : str(lead)
            },
        ],

        response_format={
            "type" : "json_schema",
            "json_schema" : {
                "name" : "lead_qualification",
                "schema" : LeadQualification.model_json_schema(),
                "strict" : True
            }
        }
    )

    result = response.choices[0].message.content

    return LeadQualification.model_validate_json(result)

def generate_outreach_email(
        lead : dict,
        product_description : str,
        value_proposition : str
):
    response = client.chat.completions.create(

        model="openai/gpt-oss-20b",
        messages=[
            {
                "role" : "system",
                "content" : f"""
                            You are an expert B2B sales copywriter.

                            Generate a personalized cold outreach email
                            using the lead information provided.

                            Product:
                            {product_description}

                            Value proposition:
                            {value_proposition}

                            Guidelines:
                            - Personalize the email using available lead details.
                            - Explain how the product could benefit the prospect.
                            - Keep the email concise and professional.
                            - Avoid generic marketing language.
                            - Never invent facts about the prospect.
                            - Do not make unsupported claims.
                            - Include a natural call to action.
                            - Only describe capabilities explicitly mentioned in the product description and value proposition.
                            - Never invent product features, statistics, customer results, or prospect information.
                            - Do not invent meeting dates, availability, or personal details.

                            """
            },
            {
                "role" : "user",
                "content" : str(lead)
            }
        ],
        response_format={
            "type" : "json_schema",
            "json_schema" : {
                "name" : "outreach_email",
                "schema" : OutreachEmail.model_json_schema(),
                "strict" : True
            }
        }
    )

    result = response.choices[0].message.content

    return OutreachEmail.model_validate_json(result)