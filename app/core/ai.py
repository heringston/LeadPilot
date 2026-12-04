from groq import Groq

from app.db.database import settings
from app.schemas.ai import LeadQualification


qualification_schema = LeadQualification.model_json_schema()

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
                "schema" : qualification_schema,
                "strict" : True
            }
        }
    )

    result = response.choices[0].message.content

    return LeadQualification.model_validate_json(result)