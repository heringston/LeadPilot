import streamlit as st
import requests

try:
    API_URL = st.secrets["API_URL"]
except (FileNotFoundError, KeyError):
    API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="LeadPilot",
    layout="wide"
)

st.markdown(
    """
    <style>
    [data-testid="stTab"] {
        flex: 1 1 0% !important;
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    [data-testid="stMetric"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.title("LeadPilot")
st.subheader("AI powered Lead Qualification and Outreach")

st.caption(
    "An intelligent GTM assistant that helps you identify high-potential leads "
    "and create personalized outreach."
)

st.divider()

tab_import, tab_qualification, tab_outreach, tab_management = st.tabs([
    "Lead Import",
    "AI Qualification",
    "Email Outreach",
    "Lead Management"
])

with tab_import:

    st.header("Upload Leads")

    uploaded_file = st.file_uploader(
        "Upload your leads CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:
        if st.button("Preview CSV"):
            files = {
                "file" : (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "text/csv"
                )
            }

            response = requests.post(
                f"{API_URL}/api/v1/leads/import/preview",
                files=files
            )

            if response.status_code == 200:
                preview_data = response.json()
                st.session_state["preview_data"] = preview_data

                st.divider()

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Rows", preview_data["total_rows"])
                col2.metric("Valid Leads", preview_data["valid_count"])
                col3.metric("Invalid Rows", preview_data["invalid_count"])
                col4.metric("Duplicates", preview_data["duplicate_count"])

                st.divider()

                st.subheader("Valid Leads")
                st.dataframe(
                    preview_data["valid_leads"],
                    use_container_width=True
                )

                st.divider()

                st.subheader("Invalid Rows")
                st.dataframe(
                    preview_data["invalid_rows"],
                    use_container_width=True
                )

                st.divider()

                st.subheader("Duplicate Rows")
                st.dataframe(
                    preview_data["duplicate_rows"],
                    use_container_width=True
                )

                st.success("CSV processed successfully")
            else:
                st.error(response.json()["detail"])


    if "preview_data" in st.session_state:
        if st.button("Import Valid Leads"):
                valid_leads = st.session_state["preview_data"]["valid_leads"]

                response = requests.post(
                    f"{API_URL}/api/v1/leads/import",
                    json=valid_leads
                )

                if response.status_code == 200:
                    import_results = response.json()
                    st.success(
                        f"Successfully imported {import_results["imported_count"]} leads"
                    )
                    st.info(
                        f"Skipped {import_results["skipped_count"]} duplicate leads"
                    )
                else:
                    st.error(response.json()["detail"])

with tab_qualification:

    st.header("Ideal Customer Profile (ICP)")

    icp = st.text_area(
        "Describe your ideal customer",
        placeholder="Example:  B2B SaaS companies with 50–500 employees, targeting CTOs and technical decision-makers.",
        height=120
    )

    if st.button("Save ICP"):
        if len(icp.strip()) >= 10:
            st.session_state["icp"] = icp.strip()
            st.success("ICP configuration saved!")
        else:
            st.warning("Please enter an ICP with at least 10 characters")

    st.divider()

    st.header("Lead Qualification")

    response = requests.get(
        f"{API_URL}/api/v1/leads/"
    )

    if response.status_code == 200:
        leads = response.json()
        st.write(f"Total leads available: {len(leads)}")

        if leads:
            selected_lead = st.selectbox(
                "Select a lead to qualify",
                leads,
                format_func=lambda lead: (
                    f"{lead['full_name']} - {lead['company']} (ID: {lead['id']})"
                )
            )

            if st.button("Qualify Lead"):
                if "icp" not in st.session_state:
                    st.warning("Please save your icp first")
                else:
                    response = requests.post(
                        f"{API_URL}/api/v1/leads/{selected_lead['id']}/qualify",
                        json={
                            "icp" : st.session_state["icp"]
                        }
                    )

                    if response.status_code == 200:
                        qualification_data = response.json()

                        st.success("Lead qualified successfully")

                        qualification = qualification_data['qualification']

                        st.metric(
                            "Qualification Score",
                            f"{qualification['score']} / 100"
                        )

                        st.write(
                            "Status:",
                            "Qualified" if qualification['is_qualified'] else "Not Qualified"
                        )

                        st.subheader("AI Analysis")
                        st.write(qualification["reasoning"])

                        col1, col2 = st.columns(2)

                        with col1:
                            st.subheader("Strengths")
                            for strength in qualification['strengths']:
                                st.write(f"- {strength}")

                        with col2:
                            st.subheader("Weaknesses")
                            for weakness in qualification["weaknesses"]:
                                st.write(f"- {weakness}")


                    else:
                        st.error(response.json()["detail"])
        else:
            st.info("No leads available. Import some leads first")

    else:
        st.error("Failed to fetch leads")

with tab_outreach:

    st.header("Personalized Outreach")

    response = requests.get(
        f"{API_URL}/api/v1/leads",
    )

    if response.status_code == 200:
        outreach_leads = response.json()
    else:
        outreach_leads = []
        st.error("Failed to fetch leads")

    if outreach_leads:
    
        product_description = st.text_area(
            "Describe your Product",
            placeholder="Example: An AI-powered CRM platform that helps sales teams manage leads",
            height=100
        )

        value_proposition = st.text_area(
            "What value does your product provide?",
            placeholder="Example: Helps sales teams save time, improve lead conversion, and automate repetitive tasks",
            height=100
        )
        outreach_lead = st.selectbox(
            "Select a lead for outreach",
            outreach_leads,
            format_func=lambda lead : (
                f"{lead['full_name']} - {lead['company']} (ID: {lead['id']})"
            ),
            key="outreach_lead"
        )
        if st.button("Generate Email"):
            if not product_description.strip() or not value_proposition.strip():
                st.warning("Please provide both Product Description and Value Proposition")
            else:
                response = requests.post(
                    f"{API_URL}/api/v1/leads/{outreach_lead['id']}/generate-email",
                    json={
                        "product_description" : product_description,
                        "value_proposition" : value_proposition
                    }
                )
                if response.status_code == 200:
                    email_data = response.json()
                    st.success("Generated Email Successfully")
                    email = email_data['email']
                    st.subheader("Generated Email")
                    st.text_input(
                        "Subject",
                        email['subject']
                    )
                    st.text_area(
                        "Body",
                        email['body'],
                        height = 300
                    )
                else:
                        st.error(response.json()["detail"])
    else:
        st.info("No leads availabe.Import some leads first")


with tab_management:

    st.header("Lead Management")

    if st.button("Refresh Leads"):
        st.rerun()

    management_response = requests.get(
        f"{API_URL}/api/v1/leads/"
    )

    if management_response.status_code == 200:
        all_leads = management_response.json()

        qualified_count = sum(
            1 for lead in all_leads
            if lead['is_qualified'] is True
        )

        email_count = sum(
            1 for lead in all_leads
            if lead['outreach_email_subject']
        )

        st.space("small")

        col1 , col2, col3 = st.columns([1, 1, 1])

        col1.metric("Total leads" , len(all_leads))
        col2.metric("Qualified Leads" , qualified_count)
        col3.metric("Emails Generated" , email_count)

        st.space("small")

        status_filter = st.selectbox(
                    "Filter by Qualificatiion Status",
                    ["All" , "Qualified" , "Not Qualified" , "Not Evaluated"]
        )

        filtered_leads = all_leads

        if status_filter == "Qualified":
            filtered_leads = [
                lead for lead in all_leads
                if lead['is_qualified'] is True
            ]

        elif status_filter == "Not Qualified":
            filtered_leads = [
                lead for lead in all_leads
                if lead['is_qualified'] is False
            ]

        elif status_filter == "Not Evaluated":
            filtered_leads = [
                lead for lead in all_leads
                if lead['is_qualified'] is None
            ]

        st.dataframe(
            [
                 {
                "ID": lead["id"],
                "Name": lead["full_name"],
                "Email": lead["email"],
                "Company": lead["company"],
                "Job Title": lead["job_title"],
                "Qualification Status" : (
                    "Qualified" if lead['is_qualified'] is True
                    else "Not Qualified" if lead['is_qualified'] is False
                    else "Not Evaluated"
                ),
                "Score": lead["qualification_score"],
                "Email Generated" : (
                    "Yes" if lead["outreach_email_subject"]
                    else "No"
                )
                }
                for lead in filtered_leads
            ],
            use_container_width=True
        )
    else:
        st.error("Failed to load leads")


st.divider()

st.caption(
    "LeadPilot | AI-Powered GTM Assistant | Built with FastAPI, "
    "PostgreSQL, Streamlit & Groq"
)