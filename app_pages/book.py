import datetime
import re

import mysql.connector
import streamlit as st

from db import run_query, call_procedure, book_flight
from ui import tl

# ---------------------------------------------------------------
# Page memory (kept between button clicks)
# ---------------------------------------------------------------
DEFAULTS = {
    "dep": "IST",
    "arr": "LHR",
    "date_choice": datetime.date(2026, 12, 5),
    "strip_center": None,
    "travel_date": None,
    "do_search": False,
    "searched": False,
    "search_key": None,
    "flights": [],
    "selected_flight": None,
    "selected_seat_id": None,
    "seat_flight_id": None,
    "booking_result": None,
    "celebrate": False,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def show_steps(current):
    names = ["Search", "Choose flight", "Passenger, seat and payment", "Confirmation"]
    html = '<div class="steps">'
    for i, name in enumerate(names, start=1):
        css = "done" if i < current else "current" if i == current else ""
        mark = "✓" if i < current else str(i)
        html += f'<div class="step {css}"><span class="dot">{mark}</span>{name}</div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)


def flight_ids(flight):
    return run_query(
        "SELECT FlightID, AircraftID FROM Flights WHERE FlightNumber = %s AND DepartureDateTime = %s",
        (flight["FlightNumber"], flight["DepartureDateTime"]),
    )[0]


def seats_and_taken(flight_id, aircraft_id):
    seats = run_query(
        "SELECT SeatID, SeatNumber, SeatClass, SeatType, SelectionFee "
        "FROM Seats WHERE AircraftID = %s ORDER BY SeatID",
        (aircraft_id,),
    )
    taken = run_query(
        "SELECT SeatID FROM Reservations "
        "WHERE FlightID = %s AND ReservationStatus IN ('Confirmed', 'Pending')",
        (flight_id,),
    )
    return seats, {t["SeatID"] for t in taken}


# ---------------------------------------------------------------
# Button actions
# ---------------------------------------------------------------
def route_changed():
    st.session_state.searched = False
    st.session_state.flights = []
    st.session_state.selected_flight = None
    st.session_state.booking_result = None


def swap_airports():
    st.session_state.dep, st.session_state.arr = st.session_state.arr, st.session_state.dep
    route_changed()


def request_search():
    st.session_state.strip_center = st.session_state.date_choice
    st.session_state.travel_date = st.session_state.date_choice
    st.session_state.do_search = True


def pick_day(day):
    st.session_state.travel_date = day
    st.session_state.do_search = True


def shift_strip(days):
    st.session_state.strip_center = st.session_state.strip_center + datetime.timedelta(days=days)


def select_flight(flight):
    st.session_state.selected_flight = flight
    st.session_state.booking_result = None


def choose_seat(seat_id):
    st.session_state.selected_seat_id = seat_id


def new_booking():
    for key in ("selected_flight", "booking_result", "selected_seat_id", "seat_flight_id"):
        st.session_state[key] = None
    st.session_state.flights = []
    st.session_state.searched = False


# ---------------------------------------------------------------
# Header and search box
# ---------------------------------------------------------------
st.markdown(
    '<div class="hero">'
    '<svg class="hero-art" width="380" height="140" viewBox="0 0 380 140" fill="none" aria-hidden="true">'
    '<circle cx="330" cy="46" r="28" fill="#FF9A3C"></circle>'
    '<path d="M10 124 C 110 30, 220 130, 300 60" stroke="#7FE0C4" stroke-width="3" '
    'stroke-dasharray="2 10" stroke-linecap="round"></path>'
    '<path d="M290 54l20-4-7 18-5-8z" fill="#7FE0C4"></path></svg>'
    '<div class="brand">✈ ECOT AIRLINES</div>'
    "<h1>Ready to fly?</h1>"
    "<p>Search your route, compare nearby days and choose your seat.</p></div>",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------
# Confirmation (shown alone, without the search box and the steps)
# ---------------------------------------------------------------
def show_confirmation(result):
    if st.session_state.celebrate:
        st.balloons()
        st.session_state.celebrate = False
    st.success("Your booking is confirmed and your ticket has been issued.")
    st.markdown(
        f'<div class="pass"><div class="top">✈ ECOT AIRLINES · E-TICKET {result["ticket_number"]}</div>'
        f'<div class="body">'
        f'<div><div class="label">PASSENGER</div><div class="value">{result["passenger"]}</div></div>'
        f'<div><div class="label">FLIGHT</div><div class="value">{result["flight"]}</div></div>'
        f'<div><div class="label">ROUTE</div><div class="value">{result["route"]}</div></div>'
        f'<div><div class="label">DATE</div><div class="value">{result["departure"]:%d %b %Y}</div></div>'
        f'<div><div class="label">DEPARTURE</div><div class="value">{result["departure"]:%H:%M}</div></div>'
        f'<div><div class="label">SEAT</div><div class="value">{result["seat"]} · {result["seat_class"]}</div></div>'
        f'<div><div class="label">PAID</div><div class="value">{tl(result["amount"])}</div></div>'
        f'</div><div class="pass-foot">Keep your ticket number. You can view or cancel this booking on the '
        f'Manage booking page with your ticket number and email.</div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    b1, b2, _ = st.columns([1.3, 1.3, 3])
    if b1.button("Manage this booking", key="manage_btn", type="primary", use_container_width=True):
        st.session_state.m_lookup = (result["ticket_number"], result["email"])
        st.session_state.m_cancelled = False
        st.switch_page("app_pages/manage.py")
    b2.button("Book another flight", key="another_btn", on_click=new_booking, use_container_width=True)


if st.session_state.booking_result:
    show_confirmation(st.session_state.booking_result)
    st.stop()

UPCOMING = "f.FlightStatus IN ('Scheduled', 'Delayed') AND f.DepartureDateTime >= CURDATE()"

airports = run_query("SELECT AirportCode, City, AirportName FROM Airports ORDER BY City")
airport_city = {a["AirportCode"]: a["City"] for a in airports}
airport_label = {a["AirportCode"]: f'{a["City"]} ({a["AirportCode"]})' for a in airports}

# Only airports that have upcoming flights
origins = run_query(
    "SELECT DISTINCT dep.AirportCode FROM Flights AS f "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    f"WHERE {UPCOMING}"
)
origin_codes = sorted((o["AirportCode"] for o in origins), key=lambda c: airport_city[c])
if not origin_codes:
    st.info("There are no upcoming flights. Run database/06_demo_data.sql to add demo flights.")
    st.stop()
if st.session_state.dep not in origin_codes:
    st.session_state.dep = origin_codes[0]

# Only destinations that can be reached from the selected departure airport
destinations = run_query(
    "SELECT DISTINCT ar.AirportCode FROM Flights AS f "
    "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
    "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
    f"WHERE dep.AirportCode = %s AND {UPCOMING}",
    (st.session_state.dep,),
)
dest_codes = sorted((d["AirportCode"] for d in destinations), key=lambda c: airport_city[c])
if st.session_state.arr not in dest_codes:
    st.session_state.arr = dest_codes[0]

with st.container(border=True, key="search_box"):
    c1, c2, c3, c4, c5 = st.columns([3, 0.55, 3, 2.2, 1.6], vertical_alignment="bottom")
    c1.selectbox("From", origin_codes, key="dep", format_func=lambda c: airport_label[c],
                 on_change=route_changed)
    c2.button("⇄", key="swap_btn", on_click=swap_airports, help="Swap departure and arrival",
              use_container_width=True)
    c3.selectbox("To", dest_codes, key="arr", format_func=lambda c: airport_label[c],
                 on_change=route_changed)
    c4.date_input("Departure date", key="date_choice", format="DD.MM.YYYY")
    c5.button("Search", key="search_btn", type="primary", on_click=request_search,
              use_container_width=True)

if st.session_state.do_search and st.session_state.travel_date:
    st.session_state.do_search = False
    st.session_state.searched = True
    st.session_state.selected_flight = None
    st.session_state.booking_result = None
    dep, arr, day = st.session_state.dep, st.session_state.arr, st.session_state.travel_date
    st.session_state.search_key = (dep, arr, day)
    st.session_state.flights = call_procedure("sp_search_flights", (dep, arr, day))

if st.session_state.booking_result:
    step = 4
elif st.session_state.selected_flight:
    step = 3
elif st.session_state.searched:
    step = 2
else:
    step = 1
show_steps(step)

# ---------------------------------------------------------------
# Fare strip (searched day in the middle, 5 days before and after) and results
# ---------------------------------------------------------------
if st.session_state.searched and step < 4:
    dep, arr, day = st.session_state.search_key
    center = st.session_state.strip_center
    strip_days = [center + datetime.timedelta(days=i) for i in range(-5, 6)]

    fares = run_query(
        "SELECT DATE(f.DepartureDateTime) AS flight_date, MIN(f.BasePrice) AS lowest_fare "
        "FROM Flights AS f "
        "INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID "
        "INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID "
        "WHERE dep.AirportCode = %s AND ar.AirportCode = %s "
        "AND f.FlightStatus IN ('Scheduled', 'Delayed') "
        "AND DATE(f.DepartureDateTime) BETWEEN %s AND %s "
        "GROUP BY DATE(f.DepartureDateTime)",
        (dep, arr, strip_days[0], strip_days[-1]),
    )
    fare_on = {row["flight_date"]: row["lowest_fare"] for row in fares}
    lowest = min(fare_on.values()) if fare_on else None

    with st.container(border=True, key="fare_strip"):
        cols = st.columns([0.55] + [1] * 11 + [0.55], gap="small")
        cols[0].button("‹", key="strip_prev", on_click=shift_strip, args=(-1,), help="Earlier days",
                       use_container_width=True)
        for col, d in zip(cols[1:-1], strip_days):
            fare = fare_on.get(d)
            price = "—" if fare is None else tl(fare) + (" ★" if fare == lowest else "")
            state = "sel" if d == day else ("has" if fare is not None else "none")
            col.button(f"{d:%a}\n{d:%d %b}\n{price}", key=f"day_{state}_{d:%Y%m%d}",
                       disabled=fare is None, on_click=pick_day, args=(d,), use_container_width=True)
        cols[-1].button("›", key="strip_next", on_click=shift_strip, args=(1,), help="Later days",
                        use_container_width=True)
        st.caption("Lowest fare of each day · ★ cheapest day in this view · — no flight")

    flights = st.session_state.flights
    st.markdown(f"#### {airport_city[dep]} → {airport_city[arr]} · {day:%A, %d %B %Y}")

    if not flights:
        st.info("There is no flight on this day. Choose a day with a price in the strip above.")

    for flight in flights:
        ids = flight_ids(flight)
        seats, taken_ids = seats_and_taken(ids["FlightID"], ids["AircraftID"])
        free = len(seats) - len(taken_ids)
        minutes = int((flight["ArrivalDateTime"] - flight["DepartureDateTime"]).total_seconds() // 60)
        duration = f"{minutes // 60}h {minutes % 60:02d}m"
        status_css = "delayed" if flight["FlightStatus"] == "Delayed" else "scheduled"
        is_selected = (st.session_state.selected_flight or {}).get("FlightNumber") == flight["FlightNumber"]

        with st.container(border=True, key=f'card_{flight["FlightNumber"]}_{flight["DepartureDateTime"]:%Y%m%d%H%M}'):
            a, b, c, d = st.columns([1.3, 2.4, 1.3, 1.6], vertical_alignment="center")
            a.markdown(f'<div class="time">{flight["DepartureDateTime"]:%H:%M}</div>'
                       f'<div class="place">{dep} · {flight["departure_airport"]}</div>',
                       unsafe_allow_html=True)
            b.markdown(f'<div class="route-line">{flight["FlightNumber"]} · {duration} · Direct'
                       f'<div class="bar"><span>✈</span></div>'
                       f'<span class="badge {status_css}">{flight["FlightStatus"]}</span> '
                       f'<span class="badge seats">{free} seats left</span></div>',
                       unsafe_allow_html=True)
            c.markdown(f'<div class="time">{flight["ArrivalDateTime"]:%H:%M}</div>'
                       f'<div class="place">{arr} · {flight["arrival_airport"]}</div>',
                       unsafe_allow_html=True)
            d.markdown(f'<div class="price-note">from</div><div class="price">{tl(flight["BasePrice"])}</div>'
                       f'<div class="price-note">per passenger</div>', unsafe_allow_html=True)
            d.button("Selected ✓" if is_selected else "Select",
                     key=f'select_{flight["FlightNumber"]}_{flight["DepartureDateTime"]:%Y%m%d%H%M}',
                     type="primary" if is_selected else "secondary",
                     on_click=select_flight, args=(flight,), use_container_width=True)


# ---------------------------------------------------------------
# Seat map
# ---------------------------------------------------------------
def draw_seat_map(seats, taken_ids):
    """Cabin layout: A B C | aisle | D E F."""
    seat_at = {}
    for s in seats:
        seat_at[(int(s["SeatNumber"][:-1]), s["SeatNumber"][-1])] = s
    rows = sorted({row for row, _ in seat_at})
    letters = ["A", "B", "C", "", "D", "E", "F"]
    widths = [1, 1, 1, 0.45, 1, 1, 1]

    st.markdown('<div class="cabin-front">▲ Front of the aircraft</div>', unsafe_allow_html=True)
    header = st.columns(widths, gap="small")
    for col, letter in zip(header, letters):
        col.markdown(f'<div class="col-letter">{letter}</div>', unsafe_allow_html=True)

    current_class = None
    for row in rows:
        row_class = next(s["SeatClass"] for (r, _), s in seat_at.items() if r == row)
        if row_class != current_class:
            fee = next(s["SelectionFee"] for (r, _), s in seat_at.items() if r == row)
            st.markdown(f'<div class="cabin-class">{row_class} class · +{tl(fee)}</div>',
                        unsafe_allow_html=True)
            current_class = row_class

        cols = st.columns(widths, gap="small")
        for col, letter in zip(cols, letters):
            seat = seat_at.get((row, letter))
            if letter == "" or seat is None:
                continue
            if seat["SeatID"] in taken_ids:
                col.button("✕", key=f'seat_taken_{seat["SeatClass"]}_{seat["SeatID"]}',
                           disabled=True, use_container_width=True, help="Already reserved")
            else:
                state = "mine" if st.session_state.selected_seat_id == seat["SeatID"] else "free"
                col.button(seat["SeatNumber"], key=f'seat_{state}_{seat["SeatClass"]}_{seat["SeatID"]}',
                           use_container_width=True, on_click=choose_seat, args=(seat["SeatID"],),
                           help=f'{seat["SeatNumber"]} · {seat["SeatClass"]} · {seat["SeatType"]} · '
                                f'+{tl(seat["SelectionFee"])}')

    st.markdown('<div class="legend"><span class="first">First</span><span class="business">Business</span>'
                '<span class="economy">Economy</span><span class="mine">Your seat</span>'
                '<span class="taken">Reserved</span></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Passenger, seat and payment
# ---------------------------------------------------------------
flight = st.session_state.selected_flight

if flight and not st.session_state.booking_result:
    dep, arr, _ = st.session_state.search_key
    ids = flight_ids(flight)
    seats, taken_ids = seats_and_taken(ids["FlightID"], ids["AircraftID"])
    available = [s for s in seats if s["SeatID"] not in taken_ids]

    if st.session_state.seat_flight_id != ids["FlightID"]:
        st.session_state.seat_flight_id = ids["FlightID"]
        st.session_state.selected_seat_id = None

    st.markdown(f"### Complete your booking · {flight['FlightNumber']}")
    left, right = st.columns([2.2, 1], gap="large")

    with left:
        with st.container(border=True):
            st.markdown("##### Passenger information")
            p1, p2 = st.columns(2)
            name = p1.text_input("Name", placeholder="Ece Mina")
            surname = p2.text_input("Surname", placeholder="Örenler")
            p3, p4, p5 = st.columns([1.4, 1, 1])
            email = p3.text_input("Email", placeholder="name@email.com",
                                  help="Your ticket is linked to this email address.")
            phone = p4.text_input("Phone (optional)", placeholder="5XX XXX XX XX")
            date_of_birth = p5.date_input("Date of birth", datetime.date(2000, 1, 1),
                                          min_value=datetime.date(1920, 1, 1),
                                          max_value=datetime.date.today(), format="DD.MM.YYYY")

        with st.container(border=True):
            st.markdown("##### Seat")
            if not available:
                st.error("There are no available seats on this flight.")
                seat, selection_type = None, None
            else:
                choice = st.radio("Seat selection",
                                  ["Free seat, assigned automatically", "Choose my seat (+ seat fee)"],
                                  horizontal=True, label_visibility="collapsed")
                if choice.startswith("Free"):
                    selection_type = "Automatic"
                    economy = [s for s in available if s["SeatClass"] == "Economy"]
                    seat = (economy or available)[0]
                    st.caption(f'You will get seat {seat["SeatNumber"]} ({seat["SeatClass"]}, '
                               f'{seat["SeatType"]}) at no extra cost.')
                else:
                    selection_type = "Manual"
                    draw_seat_map(seats, taken_ids)
                    seat = next((s for s in available if s["SeatID"] == st.session_state.selected_seat_id), None)

    with right:
        with st.container(border=True):
            st.markdown("##### Your trip")
            st.markdown(f"**{airport_city[dep]} → {airport_city[arr]}**  \n"
                        f"{flight['FlightNumber']} · {flight['DepartureDateTime']:%d %b %Y, %H:%M} – "
                        f"{flight['ArrivalDateTime']:%H:%M}")
            if seat:
                st.markdown(f'Seat **{seat["SeatNumber"]}** · {seat["SeatClass"]} · {seat["SeatType"]}')
            elif selection_type == "Manual":
                st.caption("Choose a seat on the map.")

            payment_method = st.selectbox("Payment method",
                                          ["Credit Card", "Debit Card", "Digital Wallet", "Bank Transfer"])

            seat_fee = seat["SelectionFee"] if (seat and selection_type == "Manual") else 0
            total = flight["BasePrice"] + seat_fee
            st.markdown(
                f'<div class="summary-line"><span>Flight fare</span><span>{tl(flight["BasePrice"])}</span></div>'
                f'<div class="summary-line"><span>Seat selection</span>'
                f'<span>{tl(seat_fee) if seat_fee else "Free"}</span></div>'
                f'<div class="summary-total"><span>Total</span><span>{tl(total)}</span></div>',
                unsafe_allow_html=True,
            )
            st.write("")
            confirm = st.button("Confirm and pay", key="confirm_btn", type="primary", use_container_width=True)

            if confirm:
                errors = []
                if not name.strip() or not surname.strip():
                    errors.append("Enter the passenger's name and surname.")
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
                    errors.append("Enter a valid email address.")
                if seat is None:
                    errors.append("Choose a seat on the map.")
                for e in errors:
                    st.error(e)

                if not errors:
                    passenger = {"name": name.strip(), "surname": surname.strip(),
                                 "email": email.strip().lower(), "phone": phone.strip(),
                                 "date_of_birth": date_of_birth}
                    try:
                        reservation_id, ticket_number, amount = book_flight(
                            passenger, ids["FlightID"], seat["SeatID"], selection_type, payment_method)
                        st.session_state.booking_result = {
                            "ticket_number": ticket_number, "amount": amount,
                            "email": passenger["email"],
                            "passenger": f"{passenger['name']} {passenger['surname']}",
                            "flight": flight["FlightNumber"], "seat": seat["SeatNumber"],
                            "seat_class": seat["SeatClass"],
                            "route": f"{dep} → {arr}",
                            "departure": flight["DepartureDateTime"],
                        }
                        st.session_state.celebrate = True
                        st.rerun()
                    except mysql.connector.Error as e:
                        st.error(e.msg)