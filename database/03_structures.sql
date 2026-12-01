-- 03: Views, stored procedures, stored functions and triggers
USE airline_reservation_db;

-- ---------------------------------------------------------------
-- VIEWS
-- ---------------------------------------------------------------

-- View 1: Number of active reservations and remaining capacity of each flight
DROP VIEW IF EXISTS v_flight_reservation_summary;

CREATE VIEW v_flight_reservation_summary AS
SELECT f.FlightID,
       f.FlightNumber,
       dep.AirportCode AS departure_airport,
       ar.AirportCode AS arrival_airport,
       f.DepartureDateTime,
       f.FlightStatus,
       ac.Capacity,
       COUNT(r.ReservationID) AS reservation_count,
       ac.Capacity - COUNT(r.ReservationID) AS remaining_capacity
FROM Flights AS f
JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID
JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID
JOIN Aircraft AS ac ON ac.AircraftID = f.AircraftID
LEFT JOIN Reservations AS r ON r.FlightID = f.FlightID AND r.ReservationStatus IN ('Confirmed', 'Pending')
GROUP BY f.FlightID, f.FlightNumber, dep.AirportCode, ar.AirportCode, f.DepartureDateTime, f.FlightStatus, ac.Capacity;


-- View 2: All aircraft with their assigned flights
DROP VIEW IF EXISTS v_aircraft_flight_assignments;

CREATE VIEW v_aircraft_flight_assignments AS
SELECT ac.AircraftID,
       ac.RegistrationNumber,
       ac.Model,
       ac.AircraftStatus,
       f.FlightNumber,
       f.DepartureDateTime,
       f.ArrivalDateTime,
       f.FlightStatus
FROM Flights AS f
RIGHT JOIN Aircraft AS ac ON ac.AircraftID = f.AircraftID;


-- ---------------------------------------------------------------
-- STORED PROCEDURES
-- ---------------------------------------------------------------

-- Procedure 1: Search flights by departure airport, arrival airport and date
DROP PROCEDURE IF EXISTS sp_search_flights;
DELIMITER $$
CREATE PROCEDURE sp_search_flights(
    IN p_departure_code VARCHAR(10),
    IN p_arrival_code VARCHAR(10),
    IN p_travel_date DATE
)
BEGIN
    SELECT f.FlightNumber,
           dep.AirportName AS departure_airport,
           ar.AirportName AS arrival_airport,
           f.DepartureDateTime,
           f.ArrivalDateTime,
           f.BasePrice,
           f.FlightStatus
    FROM Flights AS f
    INNER JOIN Airports AS dep ON dep.AirportID = f.DepartureAirportID
    INNER JOIN Airports AS ar ON ar.AirportID = f.ArrivalAirportID
    WHERE dep.AirportCode = p_departure_code
      AND ar.AirportCode = p_arrival_code
      AND DATE(f.DepartureDateTime) = p_travel_date
      AND f.FlightStatus IN ('Scheduled', 'Delayed')
    ORDER BY f.DepartureDateTime;
END$$
DELIMITER ;


-- Procedure 2: Flights with more reservations than the average
DROP PROCEDURE IF EXISTS sp_flights_above_average;
DELIMITER $$
CREATE PROCEDURE sp_flights_above_average()
BEGIN
    SELECT f.FlightNumber, COUNT(r.ReservationID) AS reservation_count
    FROM Flights AS f
    INNER JOIN Reservations AS r ON r.FlightID = f.FlightID
    WHERE r.ReservationStatus IN ('Confirmed', 'Pending')
    GROUP BY f.FlightID, f.FlightNumber
    HAVING COUNT(r.ReservationID) > (SELECT AVG(reservation_count) FROM v_flight_reservation_summary)
    ORDER BY reservation_count DESC;
END$$
DELIMITER ;


-- ---------------------------------------------------------------
-- STORED FUNCTIONS
-- ---------------------------------------------------------------

-- Function 1: Total reservation price before payment
DROP FUNCTION IF EXISTS fn_total_reservation_price;
DELIMITER $$
CREATE FUNCTION fn_total_reservation_price(p_reservation_id INT) RETURNS DECIMAL(10,2)
READS SQL DATA
BEGIN
    DECLARE v_base_price DECIMAL(10,2);
    DECLARE v_selection_fee DECIMAL(10,2);

    SELECT f.BasePrice INTO v_base_price
    FROM Reservations AS r
    INNER JOIN Flights AS f ON f.FlightID = r.FlightID
    WHERE r.ReservationID = p_reservation_id;

    SELECT COALESCE(SUM(s.SelectionFee), 0) INTO v_selection_fee
    FROM Reservations AS r
    INNER JOIN Seats AS s ON s.SeatID = r.SeatID
    WHERE r.ReservationID = p_reservation_id AND r.SeatSelectionType = 'Manual';

    RETURN v_base_price + v_selection_fee;
END$$
DELIMITER ;


-- Function 2: Total revenue of a flight from successful payments
DROP FUNCTION IF EXISTS fn_flight_revenue;
DELIMITER $$
CREATE FUNCTION fn_flight_revenue(p_flight_number VARCHAR(20)) RETURNS DECIMAL(12,2)
READS SQL DATA
BEGIN
    DECLARE v_revenue DECIMAL(12,2);

    SELECT COALESCE(SUM(pay.Amount), 0) INTO v_revenue
    FROM Flights AS f
    INNER JOIN Reservations AS r ON r.FlightID = f.FlightID
    INNER JOIN Payments AS pay ON pay.ReservationID = r.ReservationID
    WHERE f.FlightNumber = p_flight_number AND pay.PaymentStatus = 'Successful';

    RETURN v_revenue;
END$$
DELIMITER ;


-- ---------------------------------------------------------------
-- TRIGGERS
-- ---------------------------------------------------------------

-- Trigger 1: The same seat cannot be reserved twice on the same flight
DROP TRIGGER IF EXISTS trg_check_seat_availability;
DELIMITER $$
CREATE TRIGGER trg_check_seat_availability
BEFORE INSERT ON Reservations
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT 1 FROM Reservations
        WHERE FlightID = NEW.FlightID AND SeatID = NEW.SeatID AND ReservationStatus IN ('Confirmed', 'Pending')) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'This seat is already reserved on this flight';
    END IF;
END$$
DELIMITER ;


-- Trigger 2: A ticket can only be issued for a non-cancelled reservation with a successful payment
DROP TRIGGER IF EXISTS trg_check_ticket_payment;
DELIMITER $$
CREATE TRIGGER trg_check_ticket_payment
BEFORE INSERT ON Tickets
FOR EACH ROW
BEGIN
    IF EXISTS (SELECT 1 FROM Reservations WHERE ReservationID = NEW.ReservationID AND ReservationStatus = 'Cancelled') THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'A ticket cannot be issued for a cancelled reservation';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM Payments WHERE ReservationID = NEW.ReservationID AND PaymentStatus = 'Successful') THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'A ticket can only be issued after a successful payment';
    END IF;
END$$
DELIMITER ;
