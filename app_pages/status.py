import datetime

import streamlit as st

from db import run_query
from ui import badge, page_header

page_header("✈ FLIGHT STATUS", "Is my flight on time?",
            "Enter your flight number and date to see the latest status.")

FLIGHT_SQL = (
    "SELECT f.FlightNumber, f.DepartureDateTime, f.ArrivalDateTime, f.FlightStatus, "
    "dep.AirportCode AS dep_code, dep.AirportName AS dep_name, dep.City AS dep_city, "
    "ar.AirportCode AS arr_code, ar.AirportName AS arr_name, ar.City AS arr_city, "
    "ac.Model, ac.RegistrationNumber "
    "FROM Flights AS f "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
    "INNER JOIN Aircraft AS ac ON ac.AircraftID = f.AircraftID "
    "WHERE f.FlightNumber = %s AND DATE(f.DepartureDateTime) = %s"
)

with st.container(border=True):
    c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
    number = c1.text_input("Flight number", placeholder="EA4101", key="s_number")
    day = c2.date_input("Date", datetime.date(2026, 12, 5), format="DD.MM.YYYY", key="s_date")
    if c3.button("Check status", key="status_btn", type="primary", use_container_width=True):
        st.session_state.s_lookup = (number.strip().upper(), day)

lookup = st.session_state.get("s_lookup")
if lookup:
    flights = run_query(FLIGHT_SQL, lookup)
    if not flights:
        st.warning(f"No flight {lookup[0]} on {lookup[1]:%d %B %Y}.")
        other_days = run_query(
            "SELECT DISTINCT DATE(DepartureDateTime) AS flight_date FROM Flights "
            "WHERE FlightNumber = %s AND DepartureDateTime >= CURDATE() ORDER BY flight_date LIMIT 6",
            (lookup[0],),
        )
        if other_days:
            st.caption("This flight also operates on: "
                       + ", ".join(f'{d["flight_date"]:%d %b %Y}' for d in other_days))
    for f in flights:
        minutes = int((f["ArrivalDateTime"] - f["DepartureDateTime"]).total_seconds() // 60)
        with st.container(border=True):
            st.markdown(f'<div class="status-head"><span class="trip-route">{f["FlightNumber"]} · '
                        f'{f["dep_city"]} → {f["arr_city"]}</span>{badge(f["FlightStatus"])}</div>',
                        unsafe_allow_html=True)
            a, b, c = st.columns([1.3, 2, 1.3], vertical_alignment="center")
            a.markdown(f'<div class="time">{f["DepartureDateTime"]:%H:%M}</div>'
                       f'<div class="place">{f["dep_code"]} · {f["dep_name"]}</div>'
                       f'<div class="place">{f["DepartureDateTime"]:%a, %d %b %Y}</div>',
                       unsafe_allow_html=True)
            b.markdown(f'<div class="route-line">{minutes // 60}h {minutes % 60:02d}m · Direct'
                       f'<div class="bar"><span>✈</span></div>{f["Model"]} · {f["RegistrationNumber"]}</div>',
                       unsafe_allow_html=True)
            c.markdown(f'<div class="time" style="text-align:right">{f["ArrivalDateTime"]:%H:%M}</div>'
                       f'<div class="place" style="text-align:right">{f["arr_code"]} · {f["arr_name"]}</div>'
                       f'<div class="place" style="text-align:right">{f["ArrivalDateTime"]:%a, %d %b %Y}</div>',
                       unsafe_allow_html=True)
            if f["FlightStatus"] == "Delayed":
                st.info("This flight is delayed. The times above are the updated times.")
            elif f["FlightStatus"] == "Cancelled":
                st.error("This flight has been cancelled. You can see your booking on the Manage booking page.")

# ---------------------------------------------------------------
# Query 9: delayed or cancelled flights
# ---------------------------------------------------------------
st.markdown("#### Delayed or cancelled flights")
disrupted = run_query(
    "SELECT f.FlightNumber, CONCAT(dep.AirportCode, ' → ', ar.AirportCode) AS route, "
    "f.DepartureDateTime, f.ArrivalDateTime, f.FlightStatus "
    "FROM Flights AS f "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
    "WHERE f.FlightStatus IN ('Delayed', 'Cancelled') AND f.DepartureDateTime >= CURDATE() "
    "ORDER BY f.DepartureDateTime"
)
if not disrupted:
    st.caption("All upcoming flights are on schedule.")
else:
    st.dataframe(
        disrupted, hide_index=True, use_container_width=True,
        column_config={
            "FlightNumber": "Flight",
            "route": "Route",
            "DepartureDateTime": st.column_config.DatetimeColumn("Departure", format="D MMM YYYY, HH:mm"),
            "ArrivalDateTime": st.column_config.DatetimeColumn("Arrival", format="D MMM YYYY, HH:mm"),
            "FlightStatus": "Status",
        },
    )