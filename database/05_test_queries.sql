-- 05: Test queries for the views, procedures, functions and triggers
-- Run these after 01, 02 and 03 (before 04, if you want the same results as the report).
USE airline_reservation_db;

-- ---------------------------------------------------------------
-- Views
-- ---------------------------------------------------------------
SELECT * FROM v_flight_reservation_summary
ORDER BY reservation_count DESC;

SELECT * FROM v_aircraft_flight_assignments
ORDER BY AircraftID, DepartureDateTime;

SELECT AircraftID, RegistrationNumber, Model, AircraftStatus
FROM v_aircraft_flight_assignments
WHERE FlightNumber IS NULL;

-- ---------------------------------------------------------------
-- Stored procedures
-- ---------------------------------------------------------------
CALL sp_search_flights('IST', 'LHR', '2026-11-21');
CALL sp_search_flights('ATH', 'HAM', '2026-11-25');

SELECT AVG(reservation_count) AS average_reservations
FROM v_flight_reservation_summary;

CALL sp_flights_above_average();

-- ---------------------------------------------------------------
-- Stored functions
-- ---------------------------------------------------------------
SELECT fn_total_reservation_price(7) AS total_price;

SELECT r.ReservationID, r.SeatSelectionType, f.BasePrice,
       fn_total_reservation_price(r.ReservationID) AS total_price
FROM Reservations AS r
INNER JOIN Flights AS f ON f.FlightID = r.FlightID
ORDER BY r.ReservationID;

SELECT fn_flight_revenue('EA1011') AS total_revenue;

SELECT FlightNumber, FlightStatus, fn_flight_revenue(FlightNumber) AS total_revenue
FROM Flights
ORDER BY total_revenue DESC;

-- ---------------------------------------------------------------
-- Trigger 1 tests
-- ---------------------------------------------------------------

-- Valid insert (rolled back to keep the sample data unchanged)
START TRANSACTION;

INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType)
VALUES (6, 1, 2, '2026-11-18 10:00:00', 'Pending', 'Manual');

SELECT * FROM Reservations WHERE FlightID = 1;

ROLLBACK;

-- Run separately: expected error "This seat is already reserved on this flight"
INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType)
VALUES (6, 1, 1, '2026-11-18 10:00:00', 'Pending', 'Manual');

-- ---------------------------------------------------------------
-- Trigger 2 tests
-- ---------------------------------------------------------------

-- Valid insert (rolled back to keep the sample data unchanged)
START TRANSACTION;

INSERT INTO Payments (ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus)
VALUES (11, 4000.00, '2026-11-18 10:00:00', 'Credit Card', 'Successful');

INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)
VALUES (11, 'EA-2026-000011', '2026-11-18 10:05:00', 4000.00, 'Issued');

SELECT * FROM Tickets WHERE ReservationID = 11;

ROLLBACK;

-- Run separately: expected error "A ticket can only be issued after a successful payment"
INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)
VALUES (11, 'EA-2026-000011', '2026-11-18 10:05:00', 4000.00, 'Issued');

-- Run separately: expected error "A ticket cannot be issued for a cancelled reservation"
INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)
VALUES (12, 'EA-2026-000012', '2026-11-18 10:05:00', 2300.00, 'Issued');
