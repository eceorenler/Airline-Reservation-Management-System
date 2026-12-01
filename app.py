import datetime
import streamlit as st
from db import run_query, call_procedure

st.set_page_config(page_title="Ecot Airlines", page_icon="✈️", layout="wide")

st.title(" Ecot Airlines")
st.subheader("Where do you want to fly?")

# Airports for the dropdowns
airports = run_query("SELECT AirportCode, City, AirportName FROM Airports ORDER BY City")
airport_codes = [a["AirportCode"] for a in airports]
airport_labels = {a["AirportCode"]: f'{a["City"]} ({a["AirportCode"]})' for a in airports}

# Search box
with st.container(border=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        departure = st.selectbox("From", airport_codes,
                                 index=airport_codes.index("IST"),
                                 format_func=lambda code: airport_labels[code])
    with col2:
        arrival = st.selectbox("To", airport_codes,
                               index=airport_codes.index("LHR"),
                               format_func=lambda code: airport_labels[code])
    with col3:
        travel_date = st.date_input("Date", datetime.date(2026, 11, 21))

    search = st.button("Search flights", type="primary", use_container_width=True)

# Results
if search:
    if departure == arrival:
        st.warning("Departure and arrival airports cannot be the same.")
    else:
        flights = call_procedure("sp_search_flights", (departure, arrival, travel_date))

        if not flights:
            st.info("No flights found for this route and date.")
        else:
            st.write(f"{airport_labels[departure]} → {airport_labels[arrival]} · "
                     f"{travel_date.strftime('%d %b %Y')} · {len(flights)} flight(s)")

            for flight in flights:
                with st.container(border=True):
                    c1, c2, c3, c4 = st.columns([1, 2, 1, 1])
                    with c1:
                        st.markdown(f"### {flight['DepartureDateTime'].strftime('%H:%M')}")
                        st.caption(flight["departure_airport"])
                    with c2:
                        st.markdown(f"**{flight['FlightNumber']}**")
                        st.caption(f"Status: {flight['FlightStatus']}")
                    with c3:
                        st.markdown(f"### {flight['ArrivalDateTime'].strftime('%H:%M')}")
                        st.caption(flight["arrival_airport"])
                    with c4:
                        st.markdown(f"### {flight['BasePrice']:,.0f} TL")