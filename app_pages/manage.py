import datetime

import mysql.connector
import streamlit as st

from db import run_query, cancel_booking
from ui import tl, badge, page_header

page_header("✈ MANAGE BOOKING", "Your trips",
            "Find your e-ticket, see all your bookings or cancel a reservation.")

TICKET_SQL = (
    "SELECT t.TicketNumber, t.TicketStatus, t.FareAmount, t.IssueDate, "
    "r.ReservationID, r.ReservationStatus, r.SeatSelectionType, "
    "p.Name, p.Surname, p.Email, "
    "f.FlightNumber, f.DepartureDateTime, f.ArrivalDateTime, f.FlightStatus, "
    "dep.AirportCode AS dep_code, dep.City AS dep_city, ar.AirportCode AS arr_code, ar.City AS arr_city, "
    "s.SeatNumber, s.SeatClass, s.SeatType "
    "FROM Tickets AS t "
    "INNER JOIN Reservations AS r ON r.ReservationID = t.ReservationID "
    "INNER JOIN Passengers AS p ON p.PassengerID = r.PassengerID "
    "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
    "INNER JOIN Seats AS s ON s.SeatID = r.SeatID "
    "WHERE t.TicketNumber = %s AND LOWER(p.Email) = %s"
)

HISTORY_SQL = (
    "SELECT r.ReservationID, r.ReservationStatus, r.SeatSelectionType, "
    "p.Name, f.FlightNumber, f.DepartureDateTime, f.ArrivalDateTime, f.FlightStatus, "
    "dep.AirportCode AS dep_code, dep.City AS dep_city, ar.AirportCode AS arr_code, ar.City AS arr_city, "
    "s.SeatNumber, s.SeatClass, t.TicketNumber "
    "FROM Reservations AS r "
    "INNER JOIN Passengers AS p ON p.PassengerID = r.PassengerID "
    "INNER JOIN Flights AS f ON f.FlightID = r.FlightID "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
    "INNER JOIN Seats AS s ON s.SeatID = r.SeatID "
    "LEFT JOIN Tickets AS t ON t.ReservationID = r.ReservationID "
    "WHERE LOWER(p.Email) = %s "
    "ORDER BY f.DepartureDateTime DESC"
)


def show_ticket(t):
    st.markdown(
        f'<div class="pass"><div class="top">✈ ECOT AIRLINES · E-TICKET {t["TicketNumber"]} '
        f'<span class="pass-status">{badge(t["TicketStatus"])}</span></div>'
        f'<div class="body">'
        f'<div><div class="label">PASSENGER</div><div class="value">{t["Name"]} {t["Surname"]}</div></div>'
        f'<div><div class="label">FLIGHT</div><div class="value">{t["FlightNumber"]}</div></div>'
        f'<div><div class="label">ROUTE</div><div class="value">{t["dep_code"]} → {t["arr_code"]}</div></div>'
        f'<div><div class="label">DATE</div><div class="value">{t["DepartureDateTime"]:%d %b %Y}</div></div>'
        f'<div><div class="label">DEPARTURE</div><div class="value">{t["DepartureDateTime"]:%H:%M}</div></div>'
        f'<div><div class="label">ARRIVAL</div><div class="value">{t["ArrivalDateTime"]:%H:%M}</div></div>'
        f'<div><div class="label">SEAT</div><div class="value">{t["SeatNumber"]} · {t["SeatClass"]}</div></div>'
        f'<div><div class="label">PAID</div><div class="value">{tl(t["FareAmount"])}</div></div>'
        f'<div><div class="label">FLIGHT STATUS</div><div class="value">{badge(t["FlightStatus"])}</div></div>'
        f"</div></div>",
        unsafe_allow_html=True,
    )


tab_ticket, tab_history = st.tabs(["Find my ticket", "My reservations"])

# ---------------------------------------------------------------
# Find my ticket (Query 11) and cancel (Transaction 2)
# ---------------------------------------------------------------
with tab_ticket:
    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
        ticket_number = c1.text_input("Ticket number", placeholder="EA-2026-000013", key="m_ticket")
        email = c2.text_input("Email", placeholder="name@email.com", key="m_email")
        if c3.button("Find ticket", key="find_btn", type="primary", use_container_width=True):
            st.session_state.m_lookup = (ticket_number.strip().upper(), email.strip().lower())
            st.session_state.m_cancelled = False

    lookup = st.session_state.get("m_lookup")
    if lookup:
        rows = run_query(TICKET_SQL, lookup)
        if not rows:
            st.error("We couldn't find a ticket with this ticket number and email. Check both and try again.")
        else:
            t = rows[0]
            if st.session_state.get("m_cancelled"):
                st.success("Your reservation has been cancelled. The seat is available for other passengers again.")
            show_ticket(t)

            st.write("")
            can_cancel = (t["ReservationStatus"] != "Cancelled"
                          and t["FlightStatus"] in ("Scheduled", "Delayed")
                          and t["DepartureDateTime"] > datetime.datetime.now())
            with st.container(border=True):
                st.markdown("##### Cancel reservation")
                if t["ReservationStatus"] == "Cancelled":
                    st.caption("This reservation is already cancelled.")
                elif not can_cancel:
                    st.caption("This reservation can no longer be cancelled because the flight has departed, "
                               "is completed or was cancelled by the airline.")
                else:
                    sure = st.checkbox(f'I want to cancel my reservation on {t["FlightNumber"]} '
                                       f'({t["DepartureDateTime"]:%d %b %Y}). This cannot be undone.')
                    if st.button("Cancel reservation", key="cancel_btn", disabled=not sure):
                        try:
                            cancel_booking(t["ReservationID"])
                            st.session_state.m_cancelled = True
                            st.rerun()
                        except mysql.connector.Error as e:
                            st.error(e.msg)

# ---------------------------------------------------------------
# My reservations (Query 3: reservation history of a passenger)
# ---------------------------------------------------------------
with tab_history:
    with st.container(border=True):
        c1, c2 = st.columns([4, 1], vertical_alignment="bottom")
        history_email = c1.text_input("Email", placeholder="name@email.com", key="h_email")
        if c2.button("Show bookings", key="history_btn", type="primary", use_container_width=True):
            st.session_state.h_lookup = history_email.strip().lower()

    if st.session_state.get("h_lookup"):
        bookings = run_query(HISTORY_SQL, (st.session_state.h_lookup,))
        if not bookings:
            st.info("There are no bookings for this email address.")
        else:
            now = datetime.datetime.now()
            upcoming = [b for b in bookings if b["DepartureDateTime"] >= now]
            past = [b for b in bookings if b["DepartureDateTime"] < now]
            st.markdown(f'#### Hello {bookings[0]["Name"]} · {len(bookings)} booking'
                        f'{"s" if len(bookings) > 1 else ""}')

            for title, group in (("Upcoming trips", sorted(upcoming, key=lambda b: b["DepartureDateTime"])),
                                 ("Past trips", past)):
                if not group:
                    continue
                st.markdown(f"##### {title}")
                for b in group:
                    with st.container(border=True):
                        a, c, d, e = st.columns([1.2, 2, 1.6, 1.6], vertical_alignment="center")
                        a.markdown(f'<div class="time small">{b["DepartureDateTime"]:%d %b}</div>'
                                   f'<div class="place">{b["DepartureDateTime"]:%a · %H:%M}</div>',
                                   unsafe_allow_html=True)
                        c.markdown(f'<div class="trip-route">{b["dep_city"]} → {b["arr_city"]}</div>'
                                   f'<div class="place">{b["FlightNumber"]} · {b["dep_code"]} → {b["arr_code"]}</div>',
                                   unsafe_allow_html=True)
                        d.markdown(f'<div class="place">Seat <b>{b["SeatNumber"]}</b> · {b["SeatClass"]}</div>'
                                   f'<div class="place">Ticket {b["TicketNumber"] or "not issued"}</div>',
                                   unsafe_allow_html=True)
                        e.markdown(f'<div style="text-align:right">{badge(b["ReservationStatus"])} '
                                   f'{badge(b["FlightStatus"])}</div>', unsafe_allow_html=True)