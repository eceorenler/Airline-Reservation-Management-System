from pathlib import Path

import streamlit as st

STATUS_CSS = {
    "Scheduled": "scheduled", "Confirmed": "scheduled", "Successful": "scheduled", "Issued": "scheduled",
    "Active": "scheduled",
    "Delayed": "delayed", "Pending": "delayed", "Maintenance": "delayed",
    "Cancelled": "cancelled", "Failed": "cancelled", "Inactive": "cancelled",
    "Completed": "completed",
}


def load_css():
    css = (Path(__file__).parent / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def tl(amount):
    return f"{amount:,.0f} TL"


def badge(status):
    return f'<span class="badge {STATUS_CSS.get(status, "completed")}">{status}</span>'


def page_header(eyebrow, title, subtitle):
    """Smaller version of the booking page banner, for the other customer pages."""
    st.markdown(f'<div class="hero compact"><div class="brand">{eyebrow}</div>'
                f"<h1>{title}</h1><p>{subtitle}</p></div>", unsafe_allow_html=True)


def admin_header(title, subtitle):
    """Calmer, white header for the staff pages."""
    st.markdown(f'<div class="admin-head"><div class="eyebrow">STAFF · ECOT AIRLINES</div>'
                f"<h1>{title}</h1><p>{subtitle}</p></div>", unsafe_allow_html=True)