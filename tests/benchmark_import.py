import time
import uuid
import requests

API_URL="http://127.0.0.1:8000/api/v1/leads"

def generate_leads(count):

    leads = []

    for i  in range(count):
        leads.append({
            "full_name" : f"Benchmark User {i}",
            "email" : f"benchmark_{uuid.uuid4().hex[:10]}@example.com",
            "company" : f"Benchmark Company {i}",
            "job_title": "CTO",
            "industry": "Software",
            "company_size": "100",
            "location": "India",
            "website": "https://example.com"
        })

    return leads

def benchmark_import(count , leads = None):

    if leads is None:
        leads = generate_leads(count)

    print(f"Generated Leads {len(leads)}")

    start_time = time.perf_counter()

    response = requests.post(
        f"{API_URL}/import",
        json=leads
    )

    end_time = time.perf_counter()

    elapsed_time = end_time - start_time

    print(f"Leads : {count}")
    print(f"Status Code : {response.status_code}")
    print(f"Reponse Time : {elapsed_time:.4f} seconds")

    if response.status_code == 200:
        print(f"Imported Leads : {response.json()['imported_count']}")
    else:
        print("Error importing leads")

def benchmark_get(skip, limit):

    start_time = time.perf_counter()

    response = requests.get(
        f"{API_URL}",
        params={"skip" : skip , "limit" : limit}
    )

    get_time = time.perf_counter() - start_time

    print(f"Skip : {skip} , Limit : {limit}")
    print(f"Status Code : {response.status_code}")
    print(f"Reponse time : {get_time}")

    if response.status_code == 200:
        print(f"Returned Leads : {len(response.json())}")

def benchmark_qualification(lead_id , icp):

    start_time = time.perf_counter()

    response = requests.post(
        f"{API_URL}/{lead_id}/qualify",
        json={"icp" : icp}
    )

    qualify_time = time.perf_counter() - start_time

    print(f"Elapsed Time : {qualify_time}")
    print(f"Lead id  : {lead_id}")
    print(f"Status Code : {response.status_code}")

    if response.status_code == 200:
        print(f"Score : {response.json()['qualification']['score']}")
    else:
        print("Error Qualifying Lead")


def benchmark_outreach(lead_id , product_description, value_proposition):

    start_time = time.perf_counter()

    response = requests.post(
        f"{API_URL}/{lead_id}/generate-email",
        json={
            "product_description" : product_description,
            "value_proposition" : value_proposition
        }
    )

    outreach_time = time.perf_counter() - start_time

    print(f"Status Code : {response.status_code}")
    print(f"Lead id : {lead_id}")
    print(f"Response Time : {outreach_time}")

    if response.status_code == 200:
        print(f"Email Generated")
    else:
        print("Error Generating Email")
