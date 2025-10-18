import streamlit as st
import pandas as pd
import requests
import io
import json, time, copy, base64
import os,sys
from dotenv import load_dotenv
import urllib3 
from urllib3.exceptions import InsecureRequestWarning
urllib3.disable_warnings()
from requests_toolbelt.utils import dump 
from utils import stapis_client as stapiclient

import logging





# load_dotenv(dotenv_path="../.env")
load_dotenv()
log = os.getenv("logs")
logFile = log+"/script.log"
# logging.basicConfig(
#     filename=logFile,
#     format="%(asctime)s - %(levelname)-5s - %(filename)s:%(funcName)s:%(lineno)d - %(message)s",
#     level=logging.INFO,
#     datefmt='%Y-%m-%d %H:%M:%S'
# )
log_format = "%(asctime)s - %(levelname)-5s - %(filename)s:%(funcName)s:%(lineno)d - %(message)s"
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

logging.basicConfig(
    filename=logFile,
    format=log_format,
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S'
)

formatter = logging.Formatter(log_format, datefmt='%Y-%m-%d %H:%M:%S')

# File handler
file_handler = logging.FileHandler(logFile)
file_handler.setFormatter(formatter)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)

if not logger.handlers:
    file_handler = logging.FileHandler(logFile)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
st.title("Patch Secure Transport and add output")
# log_area = st.container()




dataset_with_patch_bodies = st.file_uploader("Upload dataset Excel file here", type="xlsx")
ST_hostname = st.text_input("ST hostname")
ST_port = st.text_input("8444 or 444")
ST_username = st.text_input("username for admin interface")
ST_password = st.text_input("Password for admin interface")
output_container = st.container()
log_area = st.container()
request1_st = st.empty()
request2_st = st.empty()
response1_st = st.empty()
response2_st = st.empty()
index_st = st.empty()



with open('sample_patch/sample_account_patch.json') as file:
    sample_patch_account = json.load(file)
    #sample_patch_account = json.dumps(sample_patch_account)
with open('sample_patch/sample_subscription_patch.json') as file:
    sample_patch_subscription = json.load(file)

def patch(STurl_rcv, csrftoken, req_headers, session_rcv, stTimeout, input_excel):
    df = pd.read_excel(input_excel)

    total = len(df)
    progress = st.progress(0)
    results = []

    st.write(f"🔧 Starting patch process for {total} records...")
    with st.expander("🪵 Live patch log", expanded=True):
        log_placeholder = st.empty()

    # To accumulate readable logs line-by-line
    live_log = ""

    for index, row in df.iterrows():
        account_name = row["account_name"]
        subscription_id = row["subscription_id"]
        account_patch_url = f"{STurl_rcv}accounts/{account_name}"
        subscription_patch_url = f"{STurl_rcv}subscriptions/{subscription_id}"
        account_patch_body = json.loads(row["account_patch_req"])

        st.write(f"🔹 Processing {index+1}/{total}: `{account_name}`")

        try:
            # Account Patch
            response1 = stapiclient.PatchGeneric(
                csrftoken, req_headers["Referer"], account_patch_url,
                session_rcv, stTimeout, account_patch_body
            )

            # Subscription Patch
            response2 = stapiclient.PatchGeneric(
                csrftoken, req_headers["Referer"], subscription_patch_url,
                session_rcv, stTimeout, sample_patch_subscription
            )

            # Determine status
            if response1.status_code == 204 and response2.status_code == 204:
                msg = f"✅ Row {index+1}: `{account_name}` - Success"
            else:
                msg = (
                    f"❌ Row {index+1}: `{account_name}` - "
                    f"Account({response1.status_code}), Subscription({response2.status_code})"
                )

            results.append({
                "Row": index + 1,
                "Account": account_name,
                "Account_Status": response1.status_code,
                "Subscription_Status": response2.status_code,
                "Result": "Success" if (response1.status_code == 204 and response2.status_code == 204) else "Fail"
            })

            logger.info(msg)

        except Exception as e:
            msg = f"💥 Row {index+1}: `{account_name}` - Exception: {e}"
            logger.error(msg)
            results.append({
                "Row": index + 1,
                "Account": account_name,
                "Account_Status": "Exception",
                "Subscription_Status": "Exception",
                "Result": str(e)
            })

        # Append message line by line in UI
        live_log += msg + "\n"
        log_placeholder.markdown(f"```\n{live_log}\n```")

        progress.progress((index + 1) / total)

    st.success("🎉 All patch requests processed!")

    result_df = pd.DataFrame(results)
    st.divider()
    st.subheader("📊 Summary of Patch Results")
    st.dataframe(result_df)

# def patch(STurl_rcv,csrftoken,req_headers, session_rcv, stTimeout,input_excel):
#     with log_area:
#         df = pd.read_excel(input_excel)

#         #Each row have 2 patchrequests
#         #first patch request
        
#         for index, row in df.iterrows():
            
#             index_st.text(f"index {index}")
#             account_patch_url = STurl_rcv + "accounts/" + row['account_name']
#             account_patch_body = json.loads(row['account_patch_req'])
#             subscription_patch_url = STurl_rcv + "subscriptions/" + row['subscription_id']
#             request1_st.text(f"First Patch (Account): url: {account_patch_url}, body: {account_patch_body}")
#             response1 = stapiclient.PatchGeneric(csrftoken,req_headers['Referer'], account_patch_url, session_rcv, stTimeout, account_patch_body)
#             if response1.status_code != 204 :
#                 response1_st.error(f"Something wrong! {response1}")
            
#             request2_st.text(f"Second Patch (subscription) : url : {subscription_patch_url}, body :{sample_patch_subscription}")
#             response2 = stapiclient.PatchGeneric(csrftoken,req_headers['Referer'], subscription_patch_url, session_rcv, stTimeout, sample_patch_subscription)
#             if response2.status_code != 204:
#                 response2_st.error(f"Something wrong! {response2}")
#             # time.sleep(1200)

def processdata():
    with output_container:
    
        url = f"https://{ST_hostname}:{ST_port}/api/v2.0/"
        login_url = url + "myself"
        method = "POST"
        cred_string = f"{ST_username}:{ST_password}"
        cred_bytes = cred_string.encode("utf-8")
        creds = base64.b64encode(cred_bytes)
        creds = creds.decode("utf-8")
    
        st.write("URL will be  : "+login_url)
        st.write("credentials used will be  : "+creds)
        st.write("attempting a login")
        referer = 'arpit'
        sessionMgt = requests.Session()
        with st.spinner("Logging in..."):
            # time.sleep(1)
            session,response,headers = stapiclient.stLogin(creds, login_url, sessionMgt, referer)
            





        # Once done
        if response.status_code == 200:
            st.success(" Login successful!")
            st.json(response.json())
            csrftoken = response.headers['csrfToken']
            patch(url,csrftoken,headers, session, 120,dataset_with_patch_bodies)
        else:
            st.error(f"Login failed! Status: {response.status_code}")


st.button("Submit", on_click=processdata)

st.markdown("---")
st.write("Sample account patch:")
st.json(sample_patch_account)
st.write("Sample subscription patch:")
st.json(sample_patch_subscription)

