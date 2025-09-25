import streamlit as st
import pandas as pd
import requests
import random

USE_ZERBOUNCE = True  
ZEROBOUNCE_API_KEY = "1c47a386e86e4318ac8668adfa2c94e4" 

def generate_emails(firstname, lastname, domain):
    firstname = firstname.lower()
    lastname = lastname.lower()
    fi = firstname[0]
    li = lastname[0]

    patterns = [
        f"{firstname}@{domain}",
        f"{firstname}{lastname}@{domain}",
        f"{lastname}@{domain}",
        f"{firstname}.{lastname}@{domain}",
        f"{firstname}.{li}@{domain}",
        f"{fi}.{lastname}@{domain}",
        f"{lastname}.{firstname}@{domain}",
        f"{fi}{lastname}@{domain}",
        f"{lastname}{fi}@{domain}",
        f"{firstname}_{lastname}@{domain}",
        f"{lastname}_{firstname}@{domain}",
        f"{firstname}-{lastname}@{domain}",
        f"{lastname}-{firstname}@{domain}",
        f"{li}{firstname}@{domain}",
        f"{li}{li}@{domain}"
    ]
    return patterns

def verify_email(email, mock=False):
    if mock:
        
        return random.random() < 0.3

    if USE_ZERBOUNCE:
        url = f"https://api.zerobounce.net/v2/validate?api_key={ZEROBOUNCE_API_KEY}&email={email}"
        try:
            response = requests.get(url)
            data = response.json()
            status = data.get("status", "")
            return status == "valid"
        except:
            return False
    else:
       
        return False

st.title("Email Scraper & Verifier")
st.markdown("Upload a CSV with `first_name`, `last_name`, and `domain` columns")


mock_mode = st.checkbox("Enable mock verification (no API calls)", value=True)

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

   
    required_cols = {'first_name', 'last_name', 'domain'}
    if not required_cols.issubset(set(df.columns)):
        st.error("CSV must contain columns: first_name, last_name, domain")
    else:
        output_rows = []

        with st.spinner("Processing... please wait"):
            for index, row in df.iterrows():
                first = str(row['first_name'])
                last = str(row['last_name'])
                domain = str(row['domain'])

                possible_emails = generate_emails(first, last, domain)

                final_email = "Not Found"
                matched_pattern = "N/A"

                for email in possible_emails:
                    if verify_email(email, mock=mock_mode):
                        final_email = email
                        matched_pattern = email.split("@")[0]
                        break  
                output_rows.append({
                    "first_name": first,
                    "last_name": last,
                    "domain": domain,
                    "email": final_email,
                    "pattern_used": matched_pattern
                })

        
        result_df = pd.DataFrame(output_rows)
        st.success("Done! Here's the result:")
        st.dataframe(result_df)

        csv_data = result_df.to_csv(index=False).encode('utf-8')
        st.download_button(" Download Result CSV", csv_data, "verified_emails.csv", "text/csv")
