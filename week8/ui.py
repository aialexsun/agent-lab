"""Streamlit sends JSON to FastAPI over the Compose network."""
import httpx
import streamlit as st

st.set_page_config(page_title="Presales Copilot")
st.title("Presales Copilot")
mode = st.radio("Task", ["Kubernetes", "Estimate", "RFP draft"], horizontal=True)
with st.form("request"):
    if mode == "Estimate":
        path = "/estimate"
        st.caption("Medium VMs and one medium Postgres database. Fictional monthly prices.")
        payload = {"quantity": st.number_input("VM count", 1, 100, 3)}
    else:
        path = "/ask" if mode == "Kubernetes" else "/rfp"
        default = ("How do I roll back a Deployment to an earlier revision?"
                   if path == "/ask" else "How would you design a backup and restore process?")
        payload = {"question": st.text_area("Question", default, key=path)}
    send = st.form_submit_button("Run", type="primary")

if send:
    try:
        with st.spinner("Waiting for the API…"):
            response = httpx.post("http://api:8000" + path, json=payload, timeout=300)
            response.raise_for_status()
            result = response.json()
    except httpx.HTTPStatusError as error:
        st.error(f"API {error.response.status_code} · {error.response.text}")
        st.stop()
    except httpx.RequestError as error:
        st.error(f"Check the API container and model. {error}")
        st.stop()

    if mode == "Kubernetes":
        st.text(result["answer"])
        for item in result["sources"]:
            st.link_button(f"Source [{item['number']}]", item["url"])
    elif mode == "Estimate":
        st.table(result["items"])
        st.metric("USD per month", result["monthly_usd"])
        st.metric("CUR per month", result["monthly_cur"])
    else:
        st.warning("Draft for human review")
        st.text(result["draft"]["answer"])
        st.json(result["draft"])
    st.caption(f"{result['elapsed_ms']} ms · Request {result['request_id']}")
    with st.expander("API response"):
        st.json(result)
