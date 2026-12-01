import datetime

import mysql.connector
import streamlit as st

from db import run_query, call_procedure, update_flight
from ui import tl, admin_header

admin_header("Operations dashboard", "Flights, reservations, payments and aircraft at a glance.")

c1, c2, _ = st.columns([1.2, 1, 3])
start = c1.date_input("From", datetime.date(2026, 12, 5), format="DD.MM.YYYY", key="a_start")
days = c2.number_input("Days", min_value=1, max_value=60, value=7, step=1, key="a_days")
end = start + datetime.timedelta(days=int(days) - 1)
st.caption(f"Showing flights between {start:%d %b %Y} and {end:%d %b %Y}")

RANGE = "DATE(f.DepartureDateTime) BETWEEN %s AND %s"

tab_overview, tab_flights, tab_payments, tab_aircraft = st.tabs(
    ["Overview", "Flights and passengers", "Payments", "Aircraft"])

# ---------------------------------------------------------------
# Overview
# ---------------------------------------------------------------
with tab_overview:
    flights_n = run_query(f"SELECT COUNT(*) AS n FROM Flights AS f WHERE {RANGE} "
                          "AND f.FlightStatus <> 'Cancelled'", (start, end))[0]["n"]
    active_n = run_query("SELECT COUNT(*) AS n FROM Reservations AS r "
                         "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
                         f"WHERE {RANGE} AND r.ReservationStatus IN ('Confirmed', 'Pending')",
                         (start, end))[0]["n"]
    revenue = run_query("SELECT COALESCE(SUM(pay.Amount), 0) AS n FROM Payments AS pay "
                        "INNER JOIN Reservations AS r ON r.ReservationID = pay.ReservationID "
                        "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
                        f"WHERE {RANGE} AND pay.PaymentStatus = 'Successful'", (start, end))[0]["n"]
    pending_n = run_query("SELECT COUNT(*) AS n FROM Payments AS pay "
                          "INNER JOIN Reservations AS r ON r.ReservationID = pay.ReservationID "
                          "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
                          f"WHERE {RANGE} AND pay.PaymentStatus = 'Pending'", (start, end))[0]["n"]

    k1, k2, k3, k4 = st.columns(4)
    for col, key, label, value, note in (
        (k1, "kpi_flights", "Flights", f"{flights_n}", "excluding cancelled"),
        (k2, "kpi_res", "Active reservations", f"{active_n}", "Confirmed and Pending"),
        (k3, "kpi_rev", "Revenue", tl(revenue), "successful payments only"),
        (k4, "kpi_pending", "Pending payments", f"{pending_n}", "need follow-up"),
    ):
        with col.container(border=True, key=key):
            st.metric(label, value)
            st.caption(note)

    # View 1: reservations and remaining capacity of each flight
    st.markdown("##### Flight occupancy")
    occupancy = run_query(
        "SELECT FlightNumber, departure_airport, arrival_airport, DepartureDateTime, FlightStatus, "
        "Capacity, reservation_count, remaining_capacity "
        "FROM v_flight_reservation_summary "
        "WHERE DATE(DepartureDateTime) BETWEEN %s AND %s ORDER BY DepartureDateTime",
        (start, end),
    )
    for row in occupancy:
        row["occupancy"] = round(100 * row["reservation_count"] / row["Capacity"])
    st.dataframe(
        occupancy, hide_index=True, use_container_width=True,
        column_order=["FlightNumber", "departure_airport", "arrival_airport", "DepartureDateTime",
                      "FlightStatus", "reservation_count", "remaining_capacity", "occupancy"],
        column_config={
            "FlightNumber": "Flight",
            "departure_airport": "From",
            "arrival_airport": "To",
            "DepartureDateTime": st.column_config.DatetimeColumn("Departure", format="D MMM, HH:mm"),
            "FlightStatus": "Status",
            "reservation_count": "Reservations",
            "remaining_capacity": "Seats left",
            "occupancy": st.column_config.ProgressColumn("Occupancy", format="%d%%", min_value=0, max_value=100),
        },
    )

    left, right = st.columns(2, gap="large")
    with left:
        # Procedure 2: flights with more reservations than the average
        st.markdown("##### High-demand flights")
        st.caption("Flights with more reservations than the average of all flights")
        high = call_procedure("sp_flights_above_average")
        st.dataframe(high[:10], hide_index=True, use_container_width=True,
                     column_config={"FlightNumber": "Flight", "reservation_count": "Reservations"})
    with right:
        # Function 2: total revenue of a flight number
        st.markdown("##### Revenue by flight number")
        st.caption("Successful payments of every date this flight number operates")
        revenue_rows = run_query(
            "SELECT x.FlightNumber, fn_flight_revenue(x.FlightNumber) AS revenue "
            "FROM (SELECT DISTINCT f.FlightNumber FROM Flights AS f "
            f"WHERE {RANGE}) AS x ORDER BY revenue DESC LIMIT 10",
            (start, end),
        )
        for row in revenue_rows:
            row["revenue"] = tl(row["revenue"])
        st.dataframe(revenue_rows, hide_index=True, use_container_width=True,
                     column_config={"FlightNumber": "Flight", "revenue": "Revenue"})

    # Query 8: departures in the next 24 hours (from the start date)
    st.markdown("##### Departures in the next 24 hours")
    start_dt = datetime.datetime.combine(start, datetime.time(0, 0))
    next_day = run_query(
        "SELECT f.FlightNumber, CONCAT(dep.AirportCode, ' → ', ar.AirportCode) AS route, "
        "f.DepartureDateTime, f.FlightStatus, ac.RegistrationNumber "
        "FROM Flights AS f "
        "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
        "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
        "INNER JOIN Aircraft AS ac ON ac.AircraftID = f.AircraftID "
        "WHERE f.DepartureDateTime BETWEEN %s AND %s ORDER BY f.DepartureDateTime",
        (start_dt, start_dt + datetime.timedelta(hours=24)),
    )
    st.dataframe(next_day, hide_index=True, use_container_width=True,
                 column_config={"FlightNumber": "Flight", "route": "Route",
                                "DepartureDateTime": st.column_config.DatetimeColumn("Departure", format="HH:mm"),
                                "FlightStatus": "Status", "RegistrationNumber": "Aircraft"})

# ---------------------------------------------------------------
# Flights and passengers
# ---------------------------------------------------------------
with tab_flights:
    flights = run_query(
        "SELECT f.FlightID, f.FlightNumber, f.AircraftID, f.DepartureDateTime, f.ArrivalDateTime, "
        "f.FlightStatus, dep.AirportCode AS dep_code, ar.AirportCode AS arr_code "
        "FROM Flights AS f "
        "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
        "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
        f"WHERE {RANGE} ORDER BY f.DepartureDateTime",
        (start, end),
    )
    if not flights:
        st.info("No flights in this period.")
    else:
        flight = st.selectbox(
            "Flight", flights,
            format_func=lambda f: f'{f["FlightNumber"]} · {f["dep_code"]} → {f["arr_code"]} · '
                                  f'{f["DepartureDateTime"]:%d %b %H:%M} · {f["FlightStatus"]}',
        )
        left, right = st.columns([1.6, 1], gap="large")

        with left:
            # Query 4: passengers of a flight
            passengers = run_query(
                "SELECT s.SeatNumber, s.SeatClass, p.Name, p.Surname, p.Email, "
                "r.SeatSelectionType, r.ReservationStatus "
                "FROM Reservations AS r "
                "INNER JOIN Passengers AS p ON p.PassengerID = r.PassengerID "
                "INNER JOIN Seats AS s ON s.SeatID = r.SeatID "
                "WHERE r.FlightID = %s ORDER BY s.SeatID",
                (flight["FlightID"],),
            )
            st.markdown(f'##### Passenger list · {len(passengers)} reservations')
            st.dataframe(passengers, hide_index=True, use_container_width=True, height=420,
                         column_config={"SeatNumber": "Seat", "SeatClass": "Class",
                                        "SeatSelectionType": "Seat selection", "ReservationStatus": "Status"})

        with right:
            st.markdown("##### Update flight")
            with st.form("flight_form", border=True):
                statuses = ["Scheduled", "Delayed", "Cancelled", "Completed"]
                status = st.selectbox("Status", statuses, index=statuses.index(flight["FlightStatus"]))
                d1, d2 = st.columns(2)
                dep_date = d1.date_input("Departure date", flight["DepartureDateTime"].date(), format="DD.MM.YYYY")
                dep_time = d2.time_input("Departure time", flight["DepartureDateTime"].time(), step=300)
                a1, a2 = st.columns(2)
                arr_date = a1.date_input("Arrival date", flight["ArrivalDateTime"].date(), format="DD.MM.YYYY")
                arr_time = a2.time_input("Arrival time", flight["ArrivalDateTime"].time(), step=300)
                saved = st.form_submit_button("Save changes", type="primary", use_container_width=True)

            if saved:
                new_dep = datetime.datetime.combine(dep_date, dep_time)
                new_arr = datetime.datetime.combine(arr_date, arr_time)
                # Constraint 7: arrival after departure
                if new_arr <= new_dep:
                    st.error("Arrival must be later than departure.")
                else:
                    # Constraint 5: the aircraft cannot fly two overlapping flights
                    clash = run_query(
                        "SELECT FlightNumber, DepartureDateTime FROM Flights "
                        "WHERE AircraftID = %s AND FlightID <> %s AND FlightStatus <> 'Cancelled' "
                        "AND DepartureDateTime < %s AND ArrivalDateTime > %s",
                        (flight["AircraftID"], flight["FlightID"], new_arr, new_dep),
                    )
                    if clash and status != "Cancelled":
                        st.error(f'The aircraft is already assigned to {clash[0]["FlightNumber"]} at '
                                 f'{clash[0]["DepartureDateTime"]:%d %b %H:%M}. Choose other times.')
                    else:
                        try:
                            update_flight(flight["FlightID"], status, new_dep, new_arr)
                            st.success("Flight updated.")
                            st.rerun()
                        except mysql.connector.Error as e:
                            st.error(e.msg)
            if flight["FlightStatus"] == "Cancelled":
                st.caption(f"{len(passengers)} passengers had reservations on this flight.")

# ---------------------------------------------------------------
# Query 6: reservations with pending or failed payments
# ---------------------------------------------------------------
with tab_payments:
    wanted = st.multiselect("Payment status", ["Pending", "Failed"], default=["Pending", "Failed"])
    if wanted:
        marks = ", ".join(["%s"] * len(wanted))
        payments = run_query(
            "SELECT r.ReservationID, CONCAT(p.Name, ' ', p.Surname) AS passenger, p.Email, "
            "f.FlightNumber, f.DepartureDateTime, pay.Amount, pay.PaymentMethod, pay.PaymentStatus, "
            "r.ReservationStatus "
            "FROM Payments AS pay "
            "INNER JOIN Reservations AS r ON r.ReservationID = pay.ReservationID "
            "INNER JOIN Passengers AS p ON p.PassengerID = r.PassengerID "
            "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
            f"WHERE pay.PaymentStatus IN ({marks}) AND {RANGE} "
            "ORDER BY f.DepartureDateTime",
            (*wanted, start, end),
        )
        for row in payments:
            row["Amount"] = tl(row["Amount"])
        st.markdown(f"##### {len(payments)} payments")
        st.dataframe(payments, hide_index=True, use_container_width=True,
                     column_config={"ReservationID": "Reservation", "passenger": "Passenger",
                                    "FlightNumber": "Flight",
                                    "DepartureDateTime": st.column_config.DatetimeColumn("Departure", format="D MMM, HH:mm"),
                                    "PaymentMethod": "Method", "PaymentStatus": "Payment",
                                    "ReservationStatus": "Reservation status"})

# ---------------------------------------------------------------
# View 2: aircraft and their assigned flights
# ---------------------------------------------------------------
with tab_aircraft:
    fleet = run_query(
        "SELECT AircraftID, RegistrationNumber, Model, AircraftStatus, COUNT(FlightNumber) AS assigned_flights "
        "FROM v_aircraft_flight_assignments "
        "GROUP BY AircraftID, RegistrationNumber, Model, AircraftStatus ORDER BY AircraftID"
    )
    idle = [a for a in fleet if a["assigned_flights"] == 0]
    k1, k2, k3 = st.columns(3)
    with k1.container(border=True, key="kpi_fleet"):
        st.metric("Aircraft", len(fleet))
    with k2.container(border=True, key="kpi_active"):
        st.metric("Active", sum(a["AircraftStatus"] == "Active" for a in fleet))
    with k3.container(border=True, key="kpi_idle"):
        st.metric("Without flights", len(idle))
    st.dataframe(fleet, hide_index=True, use_container_width=True,
                 column_config={"AircraftID": "ID", "RegistrationNumber": "Registration",
                                "AircraftStatus": "Status", "assigned_flights": "Assigned flights"})