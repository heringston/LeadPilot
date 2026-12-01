import csv
import io

from pydantic import ValidationError

from app.schemas.lead import LeadCreate


def normalize_row(row: dict):
    normalized_row = {}

    for key , value in row.items():
        if isinstance(value , str):
            value = value.strip()

        if key == 'email' and value:
            value = value.lower()

        normalized_row[key] = value

    return normalized_row


def read_csv(file_content : str):

    csv_file = io.StringIO(file_content)
    reader = csv.DictReader(csv_file)

    required_columns = {"full_name", "email", "company"}

    if not reader.fieldnames :
        raise ValueError("CSV file is empty or missing headers")

    missing_columns = required_columns - set(reader.fieldnames)

    if missing_columns:
        raise ValueError(
            f"Missing required CSV colummns : {', '.join(sorted(missing_columns))}"
        )

    return reader


def validate_lead(row : dict):

    try:
        lead = LeadCreate(**row)
        return lead , None

    except ValidationError as error:
        return None , error

def process_csv(file_content : str):

    reader = read_csv(file_content)

    valid_leads = []
    invalid_rows = []
    total_rows = 0

    seen_emails = set()
    duplicate_rows = []

    for row_number , row in enumerate(reader, start=2):

        total_rows += 1

        normalized_row = normalize_row(row)
        lead , error = validate_lead(normalized_row)

        if error:
            invalid_rows.append({
                "row" : row_number,
                "error" : str(error)
            }
            )
        else:
            if lead.email in seen_emails:
                duplicate_rows.append({
                    "row" : row_number,
                    "email" : lead.email
                })
            else:
                valid_leads.append(lead)
                seen_emails.add(lead.email)

    return valid_leads, invalid_rows, duplicate_rows, total_rows

