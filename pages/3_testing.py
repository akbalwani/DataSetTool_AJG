import streamlit as st
import time
status = st.empty()

def process_data():
    for i in range(5):
        status.text(f"Processing step {i+1}/5...")
        time.sleep(0.5)
    status.success("✅ Done!")


st.button("press me", on_click=process_data)
