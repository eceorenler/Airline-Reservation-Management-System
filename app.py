import streamlit as st

from ui import load_css

st.set_page_config(page_title="Ecot Airlines", page_icon="✈️", layout="wide")
load_css()

pages = {
    "Ecot Airlines": [
        st.Page("app_pages/book.py", title="Book a flight", icon=":material/flight_takeoff:", default=True),
        st.Page("app_pages/manage.py", title="Manage booking", icon=":material/confirmation_number:"),
        st.Page("app_pages/status.py", title="Flight status", icon=":material/schedule:"),
    ],
    "Staff": [
        st.Page("app_pages/admin.py", title="Admin panel", icon=":material/dashboard:"),
    ],
}

st.navigation(pages, position="top").run()