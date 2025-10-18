import streamlit as st
import pandas as pd
import io
import json, time, copy
st.title("DataSet Generation")
st.write("takes in account and subscription json export")
st.write(" run it by the condition as default one in code right now is account['uid']) >= 7000 and account['type'] == user")

# Two uploaders
account_uploader = st.file_uploader("Upload accounts Json here", type="json", key="acc_uploader")
subscription_uploader = st.file_uploader("Upload subscription json", type="json",key="sub_uploader")


if 'active_uploader' not in st.session_state:
    st.session_state.active_uploader = None





def show_table_with_pagination(df, rows_per_page=10):
    total_rows = len(df)
    total_pages = (total_rows - 1) // rows_per_page + 1

    page_number = st.number_input(
        "Page", min_value=1, max_value=total_pages, step=1, value=1
    )
    start = (page_number - 1) * rows_per_page
    end = start + rows_per_page
    st.dataframe(df.iloc[start:end])

def convert_to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False)
    processed_data = output.getvalue()
    return processed_data



def account_upload(uploaded_file):
        try:
            # raw_bytes = uploaded_file.read()
            # # st.write(f"Raw bytes length: {len(raw_bytes)}")
            # raw_text = raw_bytes.decode("utf-8")
            # st.text_area("File content preview:", raw_text[:500])
            # # data = json.loads(uploaded_file.read().decode("utf-8"))
            # data = json.loads(raw_text)

            data = json.loads(uploaded_file.read().decode("utf-8"))

            st.success("JSON parsed successfully!")
            st.write(f"Return count: {data['resultSet']['returnCount']}")
            accounts = data['result']
            # df = pd.DataFrame(accounts)
            accounts_list = []
            affected_accounts = {}
            for i,account in enumerate(accounts):
                if account['uid'] == "7001" :
                    tmp={}
                    tmp['uid'] = account['uid']
                    tmp['gid'] = account['gid']
                    tmp['account_name'] = account['name']
                    accounts_list.append(tmp)
                

            df = pd.DataFrame(accounts_list)
            if df is not None:
                show_table_with_pagination(df)

            excel_data = convert_to_excel(df)
            st.download_button(
                label=f"⬇️ Download Excel for File accounts",
                data=excel_data,
                file_name=f"file_accounts.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
        except Exception as e:
            st.error(f"Invalid JSON format: {e}")


def subscription_upload(uploaded_file):

        try:
            data = json.loads(uploaded_file.read().decode("utf-8"))
            st.success("Subscription JSON parsed successfully!")
            st.write(f"Return count: {data['resultSet']['returnCount']}")
            subscriptions = data['result']
        except:
            st.write("Seomthing went wrong parsing subscription json")

def create_dataset(accounts_json,subscriptions_json):
    accounts = json.loads(accounts_json.read().decode("utf-8"))
    accounts = accounts['result']
    subscriptions = json.loads(subscriptions_json.read().decode("utf-8"))
    subscriptions = subscriptions['result']
    # with open(accounts_json, mode='r') as f:
    #     accounts = json.load(f)['result']


    # with open(subscriptions_json, mode='r') as f:
    #     subscriptions = json.load(f)['result']

    affected_accounts = {}

    for account in accounts:
        
        if int(account['uid']) >= 7000 and account['type'] == "user":
            print(account['name'], account['gid'])
            # tmp = {account['name'] : account}
            affected_accounts[account['name']] = account

    print(len(affected_accounts))        

    # print(affected_accounts[0])
    main_data_set = []
    for sub in subscriptions:
        print(f"subscription {sub['folder']} under account {sub['account']}, account deatils: ")
        # account = affected_accounts[sub['account']]
        if affected_accounts.get(sub['account']) is  None:
            print(sub['account'] + " not found, FIX GID condition")
        else:
            acc = affected_accounts[sub['account']]
            print(f"found! {acc['name']}")
            tmp = {
                "account_name" : acc['name'],
                "account_gid" : acc['gid'],
                "account_id" : acc['id'],
                "subscription_folder" : sub['folder'],
                "subscription_id" : sub['id']
            }
            main_data_set.append(tmp)


    print(len(main_data_set))
    df = pd.DataFrame(main_data_set)
    # df.to_excel("output.xlsx", index=False)
    return df
    
def add_request_bodies(dataset,sample_patch_body):
    with open('data/sample_account_patch.json') as file:
        sample_patch_body = json.load(file)
    new_dataset_with_patch_req = []
    df_complete_ds = dataset
    for index, row in df_complete_ds.iterrows():
        df_patchreq = row
        #print(sample_patch_body)
        #time.sleep(1000)
        temp = copy.deepcopy(sample_patch_body)
        
        #if first level folder allowed, upload allowed to the subdir 
        temp[0]['path'] = temp[0]['path'].replace("<subscriptionFolderName>",row['subscription_folder'].split("/")[1])

        print(temp)
        # temp = json.dumps(temp)
        # print(temp)
        # time.sleep(100)
        df_patchreq['account_patch_req'] = json.dumps(temp)
        new_dataset_with_patch_req.append(df_patchreq)
    
    df_new = pd.DataFrame(new_dataset_with_patch_req)
    return df_new
    # df_new.to_excel("output_with_account_patches.xlsx", index=False)
        # print(row)
        # time.sleep(2)
    pass

if st.button("Process & Generate Excel"):
     

# if account_uploader:
#     # st.session_state.active_uploader = 1
#     st.session_state.active_uploader = 'acc_uploader'
#     account_upload(account_uploader)

# if subscription_uploader:
#     st.session_state.active_uploader = 'sub_uploader'
#     placeholder1.empty()
#     with placeholder2.container():
#          st.write("Processing subsriptions")
#     # st.session_state.active_uploader = 2
#     subscription_upload(subscription_uploader)
     if not account_uploader or not subscription_uploader:
        st.warning("Please upload both account and subscription files before processing.")
     else:
        #   st.write("File upload sucess, thanks")
        # print("calling account uploader .. ..")
        # account_upload(account_uploader)
        # print("Calling ssubcription. uploader ....")
        # subscription_upload(subscription_uploader)
        print("Calling the dataset creation method")
        df_dataset  = create_dataset(account_uploader,subscription_uploader)
        df_dataset_with_request_bodies = add_request_bodies(df_dataset,'data/sample_account_patch.json')
        print("Converting excel from dataset df")
        excelop = convert_to_excel(df_dataset_with_request_bodies)
        st.download_button(
                label=f"⬇️ Download dataset excel ",
                data=excelop,
                file_name=f"df_dataset_with_request_bodies.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


