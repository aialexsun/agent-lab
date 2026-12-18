"""Send the form to the lab API running on this laptop."""
import httpx
import streamlit as st

st.title("Monthly VM estimate")
st.caption("Fictional medium VM prices in USD")
with st.form("quote"):
    quantity = st.number_input("How many VMs?", 1, 100, 3)
    submit = st.form_submit_button("Estimate")

if submit:
    try:
        response = httpx.post(
            "http://127.0.0.1:8000/ask", json={"quantity": quantity}, timeout=5
        )
        response.raise_for_status()
        st.metric("USD per month", response.json()["monthly_usd"])
    except httpx.HTTPError as error:
        st.error(f"Could not get an estimate. {error}")
