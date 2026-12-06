import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="LeadPilot",
    layout="wide"
)

st.title("LeadPilot")
st.subheader("AI powered Lead Qualification and Outreach")

st.write("Welcome to LeadPilot!")

st.divider()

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

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Rows", preview_data["total_rows"])
            col2.metric("Valid Leads", preview_data["valid_count"])
            col3.metric("Invalid Rows", preview_data["invalid_count"])
            col4.metric("Duplicates", preview_data["duplicate_count"])

            st.subheader("Valid Leads")
            st.dataframe(
                preview_data["valid_leads"],
                use_container_width=True
            )

            st.subheader("Invalid Rows")
            st.dataframe(
                preview_data["invalid_rows"],
                use_container_width=True
            )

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

