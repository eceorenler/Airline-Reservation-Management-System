import datetime
import streamlit as st
import mysql.connector


def get_connection():
    cfg = st.secrets["mysql"]
    return mysql.connector.connect(
        host=cfg["host"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )


def run_query(sql, params=None):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def call_procedure(name, params=()):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.callproc(name, params)
    rows = []
    for result in cur.stored_results():
        rows = result.fetchall()
    cur.close()
    conn.close()
    return rows


def book_flight(passenger, flight_id, seat_id, selection_type, payment_method):
    """Transaction 1: passenger -> reservation -> payment -> confirm -> ticket.
    All steps are saved together with COMMIT, or undone together with ROLLBACK."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.datetime.now()
    try:
        conn.start_transaction()

        # Use the existing passenger if the email is already registered, otherwise add a new one
        cur.execute("SELECT PassengerID FROM Passengers WHERE Email = %s", (passenger["email"],))
        row = cur.fetchone()
        if row:
            passenger_id = row[0]
        else:
            cur.execute(
                "INSERT INTO Passengers (Name, Surname, Email, Phone, DateOfBirth) "
                "VALUES (%s, %s, %s, %s, %s)",
                (passenger["name"], passenger["surname"], passenger["email"],
                 passenger["phone"] or None, passenger["date_of_birth"]),
            )
            passenger_id = cur.lastrowid

        cur.execute(
            "INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType) "
            "VALUES (%s, %s, %s, %s, 'Pending', %s)",
            (passenger_id, flight_id, seat_id, now, selection_type),
        )
        reservation_id = cur.lastrowid

        cur.execute("SELECT fn_total_reservation_price(%s)", (reservation_id,))
        amount = cur.fetchone()[0]

        cur.execute(
            "INSERT INTO Payments (ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus) "
            "VALUES (%s, %s, %s, %s, 'Successful')",
            (reservation_id, amount, now, payment_method),
        )

        cur.execute(
            "UPDATE Reservations SET ReservationStatus = 'Confirmed' WHERE ReservationID = %s",
            (reservation_id,),
        )

        ticket_number = f"EA-2026-{reservation_id:06d}"
        cur.execute(
            "INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus) "
            "VALUES (%s, %s, %s, %s, 'Issued')",
            (reservation_id, ticket_number, now, amount),
        )

        conn.commit()
        return reservation_id, ticket_number, amount
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def execute(sql, params=None):
    """Runs one INSERT / UPDATE / DELETE and saves it."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql, params or ())
        conn.commit()
        return cur.rowcount
    finally:
        cur.close()
        conn.close()


def cancel_booking(reservation_id):
    """Transaction 2 (same steps as 04_transactions.sql) plus the ticket:
    reservation -> Cancelled, ticket -> Cancelled, pending payment -> Failed."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        conn.start_transaction()
        cur.execute(
            "UPDATE Reservations SET ReservationStatus = 'Cancelled' "
            "WHERE ReservationID = %s AND ReservationStatus <> 'Cancelled'",
            (reservation_id,),
        )
        cur.execute(
            "UPDATE Tickets SET TicketStatus = 'Cancelled' WHERE ReservationID = %s",
            (reservation_id,),
        )
        cur.execute(
            "UPDATE Payments SET PaymentStatus = 'Failed' "
            "WHERE ReservationID = %s AND PaymentStatus = 'Pending'",
            (reservation_id,),
        )
        conn.commit()
    except mysql.connector.Error:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def update_flight(flight_id, status, departure, arrival):
    """Staff update of a flight's status and times."""
    return execute(
        "UPDATE Flights SET FlightStatus = %s, DepartureDateTime = %s, ArrivalDateTime = %s "
        "WHERE FlightID = %s",
        (status, departure, arrival, flight_id),
    )