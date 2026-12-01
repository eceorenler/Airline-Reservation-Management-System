-- 04: Transaction examples
-- These transactions change the data (COMMIT). Run them after 01, 02 and 03.
USE airline_reservation_db;

-- ---------------------------------------------------------------
-- Transaction 1: New reservation with payment and ticket
-- ---------------------------------------------------------------
SET @passenger_id = 4;
SET @flight_id = 1;
SET @seat_id = 2;
SET @selection_type = 'Automatic';
SET @payment_method = 'Credit Card';
SET @ticket_number = 'EA-2026-000011';

START TRANSACTION;

INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType)
VALUES (@passenger_id, @flight_id, @seat_id, '2026-11-18 11:00:00', 'Pending', @selection_type);

SET @reservation_id = LAST_INSERT_ID();

INSERT INTO Payments (ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus)
VALUES (@reservation_id, fn_total_reservation_price(@reservation_id), '2026-11-18 11:05:00', @payment_method, 'Successful');

UPDATE Reservations
SET ReservationStatus = 'Confirmed'
WHERE ReservationID = @reservation_id;

INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)
VALUES (@reservation_id, @ticket_number, '2026-11-18 11:10:00', fn_total_reservation_price(@reservation_id), 'Issued');

COMMIT;

-- Result of Transaction 1
SELECT r.ReservationID,
       CONCAT(p.Name, ' ', p.Surname) AS passenger_name,
       f.FlightNumber,
       s.SeatNumber,
       r.SeatSelectionType,
       r.ReservationStatus,
       pay.Amount,
       pay.PaymentStatus,
       t.TicketNumber
FROM Reservations AS r
INNER JOIN Passengers AS p ON p.PassengerID = r.PassengerID
INNER JOIN Flights AS f ON f.FlightID = r.FlightID
INNER JOIN Seats AS s ON s.SeatID = r.SeatID
INNER JOIN Payments AS pay ON pay.ReservationID = r.ReservationID
INNER JOIN Tickets AS t ON t.ReservationID = r.ReservationID
WHERE r.ReservationID = @reservation_id;


-- ---------------------------------------------------------------
-- Transaction 2: Reservation cancellation
-- ---------------------------------------------------------------

-- Before
SELECT r.ReservationID, r.ReservationStatus, pay.PaymentStatus
FROM Reservations AS r
INNER JOIN Payments AS pay ON pay.ReservationID = r.ReservationID
WHERE r.ReservationID = 11;

SET @cancel_reservation_id = 11;

START TRANSACTION;

UPDATE Reservations
SET ReservationStatus = 'Cancelled'
WHERE ReservationID = @cancel_reservation_id;

UPDATE Payments
SET PaymentStatus = 'Failed'
WHERE ReservationID = @cancel_reservation_id AND PaymentStatus = 'Pending';

COMMIT;

-- After
SELECT r.ReservationID, r.ReservationStatus, pay.PaymentStatus
FROM Reservations AS r
INNER JOIN Payments AS pay ON pay.ReservationID = r.ReservationID
WHERE r.ReservationID = 11;

SELECT FlightNumber, reservation_count, remaining_capacity
FROM v_flight_reservation_summary
WHERE FlightNumber = 'EA5021';
