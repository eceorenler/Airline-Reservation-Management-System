-- 02: Sample data (original Phase 2 data)
USE airline_reservation_db;

INSERT INTO Passengers (Name, Surname, Email, Phone, DateOfBirth) VALUES
('Ece Mina', 'Örenler', 'eceorenler@email.com', '541789654', '2003-10-11'),
('Yusuf Can', 'Akgüneş', 'yusufcanakgunes@email.com', '558145612', '2004-06-28'),
('Pars', 'Ordu', 'parsordu23@email.com', '575156423', '2015-12-16'),
('Mualla', 'Tezakar', 'muallatezakar@email.com', '55452704', '1956-03-16'),
('İrem', 'Uçur', 'iremucur@email.com', '589556123', '2003-05-02'),
('Okan', 'Yenice', 'okanyenice@email.com', '564753159', '1994-03-09'),
('Mustafa', 'Tuncel', 'mustafatuncel@email.com', '544226774', '2001-09-25'),
('Can', 'Tanyeli', 'cantanyeli@email.com', '5551000008', '1986-12-05'),
('Giorgios', 'Maronidis', 'giorgiosmaronidis@email.com', NULL, '2004-01-04'),
('Yazan', 'Mousa', 'yazanmousa@email.com', NULL, '1993-05-20');


INSERT INTO Airports (AirportCode, AirportName, City, Country) VALUES
('IST', 'Istanbul Airport', 'İstanbul', 'Türkiye'),
('SAW', 'Sabiha Gökçen Airport', 'İstanbul', 'Türkiye'),
('HAM', 'Hamburg Airport', 'Hamburg', 'Germany'),
('MAD', 'Madrid Barajas Airport', 'Madrid', 'Spain'),
('PSA', 'Pisa International Airport', 'Pisa', 'Italy'),
('AMS', 'Amsterdam Schiphol Airport', 'Amsterdam', 'Netherlands'),
('ORY', 'Paris Orly Airport', 'Paris', 'France'),
('ADB', 'İzmir Adnan Menderes Airport', 'İzmir', 'Türkiye'),
('JFK', 'John F. Kennedy International Airport', 'New York', 'United States'),
('LHR', 'Heathrow Airport', 'London', 'United Kingdom'),
('ATH', 'Athens International Airport', 'Athens', 'Greece'),
('DXB', 'Dubai International Airport', 'Dubai', 'UAE');


INSERT INTO Aircraft (RegistrationNumber, Model, Capacity, AircraftStatus) VALUES
('TC-7KQ92', 'Boeing 737-800', 189, 'Active'),
('TC-4MZ81', 'Airbus A320', 180, 'Active'),
('TC-9PL36', 'Boeing 737-800', 189, 'Active'),
('TC-2RX74', 'Airbus A321', 220, 'Active'),
('TC-6VN53', 'Boeing 787-9', 296, 'Active'),
('TC-8HD21', 'Airbus A320', 180, 'Active'),
('TC-3BQ67', 'Boeing 737-800', 189, 'Maintenance'),
('TC-5JW48', 'Airbus A321', 220, 'Active'),
('TC-1CY95', 'Boeing 787-9', 296, 'Inactive'),
('TC-0FT32', 'Airbus A320', 180, 'Active');


INSERT INTO Seats (AircraftID, SeatNumber, SeatClass, SeatType, SelectionFee) VALUES
(1, '1A', 'First', 'Window', 500.00),
(1, '1F', 'First', 'Window', 500.00),
(1, '2C', 'Business', 'Aisle', 500.00),
(1, '3D', 'Business', 'Aisle', 500.00),
(1, '4B', 'Business', 'Middle', 500.00),
(1, '12A', 'Economy', 'Window', 500.00),
(1, '13B', 'Economy', 'Middle', 500.00),
(1, '14C', 'Economy', 'Aisle', 500.00),
(1, '15E', 'Economy', 'Middle', 500.00),
(1, '16F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(2, '2A', 'First', 'Window', 500.00),
(2, '2F', 'First', 'Window', 500.00),
(2, '5C', 'Business', 'Aisle', 500.00),
(2, '6D', 'Business', 'Aisle', 500.00),
(2, '7B', 'Business', 'Middle', 500.00),
(2, '11A', 'Economy', 'Window', 500.00),
(2, '12E', 'Economy', 'Middle', 500.00),
(2, '13C', 'Economy', 'Aisle', 500.00),
(2, '14D', 'Economy', 'Aisle', 500.00),
(2, '15F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(3, '3A', 'First', 'Window', 500.00),
(3, '3F', 'First', 'Window', 500.00),
(3, '8B', 'Business', 'Middle', 500.00),
(3, '9C', 'Business', 'Aisle', 500.00),
(3, '10D', 'Business', 'Aisle', 500.00),
(3, '16A', 'Economy', 'Window', 500.00),
(3, '17E', 'Economy', 'Middle', 500.00),
(3, '18C', 'Economy', 'Aisle', 500.00),
(3, '19D', 'Economy', 'Aisle', 500.00),
(3, '20F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(4, '4A', 'First', 'Window', 500.00),
(4, '4F', 'First', 'Window', 500.00),
(4, '11B', 'Business', 'Middle', 500.00),
(4, '12C', 'Business', 'Aisle', 500.00),
(4, '13D', 'Business', 'Aisle', 500.00),
(4, '17A', 'Economy', 'Window', 500.00),
(4, '18B', 'Economy', 'Middle', 500.00),
(4, '19C', 'Economy', 'Aisle', 500.00),
(4, '20E', 'Economy', 'Middle', 500.00),
(4, '21F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(5, '5A', 'First', 'Window', 500.00),
(5, '5F', 'First', 'Window', 500.00),
(5, '14B', 'Business', 'Middle', 500.00),
(5, '15C', 'Business', 'Aisle', 500.00),
(5, '16D', 'Business', 'Aisle', 500.00),
(5, '22A', 'Economy', 'Window', 500.00),
(5, '23B', 'Economy', 'Middle', 500.00),
(5, '24C', 'Economy', 'Aisle', 500.00),
(5, '25E', 'Economy', 'Middle', 500.00),
(5, '26F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(6, '6A', 'First', 'Window', 500.00),
(6, '6F', 'First', 'Window', 500.00),
(6, '17B', 'Business', 'Middle', 500.00),
(6, '18D', 'Business', 'Aisle', 500.00),
(6, '19E', 'Business', 'Middle', 500.00),
(6, '23A', 'Economy', 'Window', 500.00),
(6, '24B', 'Economy', 'Middle', 500.00),
(6, '25C', 'Economy', 'Aisle', 500.00),
(6, '26E', 'Economy', 'Middle', 500.00),
(6, '27F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(7, '7A', 'First', 'Window', 500.00),
(7, '7F', 'First', 'Window', 500.00),
(7, '20B', 'Business', 'Middle', 500.00),
(7, '21C', 'Business', 'Aisle', 500.00),
(7, '22D', 'Business', 'Aisle', 500.00),
(7, '25A', 'Economy', 'Window', 500.00),
(7, '26B', 'Economy', 'Middle', 500.00),
(7, '27C', 'Economy', 'Aisle', 500.00),
(7, '28E', 'Economy', 'Middle', 500.00),
(7, '29F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(8, '8A', 'First', 'Window', 500.00),
(8, '8F', 'First', 'Window', 500.00),
(8, '23D', 'Business', 'Aisle', 500.00),
(8, '24E', 'Business', 'Middle', 500.00),
(8, '25D', 'Business', 'Aisle', 500.00),
(8, '28A', 'Economy', 'Window', 500.00),
(8, '29B', 'Economy', 'Middle', 500.00),
(8, '30C', 'Economy', 'Aisle', 500.00),
(8, '31E', 'Economy', 'Middle', 500.00),
(8, '32F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(9, '9A', 'First', 'Window', 500.00),
(9, '9F', 'First', 'Window', 500.00),
(9, '26C', 'Business', 'Aisle', 500.00),
(9, '27D', 'Business', 'Aisle', 500.00),
(9, '28D', 'Business', 'Aisle', 500.00),
(9, '31A', 'Economy', 'Window', 500.00),
(9, '32B', 'Economy', 'Middle', 500.00),
(9, '33C', 'Economy', 'Aisle', 500.00),
(9, '34E', 'Economy', 'Middle', 500.00),
(9, '35F', 'Economy', 'Window', 500.00),
-- -----------------------------------
(10, '10A', 'First', 'Window', 500.00),
(10, '10F', 'First', 'Window', 500.00),
(10, '22B', 'Business', 'Middle', 500.00),
(10, '24D', 'Business', 'Aisle', 500.00),
(10, '25B', 'Business', 'Middle', 500.00),
(10, '26A', 'Economy', 'Window', 500.00),
(10, '27B', 'Economy', 'Middle', 500.00),
(10, '28C', 'Economy', 'Aisle', 500.00),
(10, '29E', 'Economy', 'Middle', 500.00),
(10, '30F', 'Economy', 'Window', 500.00);



INSERT INTO Flights
(FlightNumber, AircraftID, DepartureAirportID, ArrivalAirportID, DepartureDateTime, ArrivalDateTime, BasePrice, FlightStatus) VALUES
('EA1011', 1, 1, 10, '2026-11-21 08:30:00', '2026-11-21 09:45:00', 3200.00, 'Scheduled'),
('EA5021', 2, 10, 1, '2026-11-21 14:45:00', '2026-11-21 22:00:00', 3500.00, 'Scheduled'),
('EA6034', 3, 1, 6, '2026-11-22 09:00:00', '2026-11-22 10:35:00', 1800.00, 'Delayed'),
('EA2045', 4, 8, 1, '2026-11-22 15:25:00', '2026-11-22 16:35:00', 9500.00, 'Scheduled'),
('EA1056', 5, 9, 10, '2026-11-23 10:00:00', '2026-11-23 21:50:00', 18000.00, 'Scheduled'),
('EA3067', 6, 12, 1, '2026-11-24 03:30:00', '2026-11-24 07:20:00', 4200.00, 'Scheduled'),
('EA1078', 8, 7, 4, '2026-11-24 12:15:00', '2026-11-24 14:20:00', 1600.00, 'Scheduled'),
('EA7089', 10, 11, 3, '2026-11-25 08:00:00', '2026-11-25 09:55:00', 2100.00, 'Cancelled'),
('EA8090', 1, 5, 7, '2026-11-26 16:50:00', '2026-11-26 18:35:00', 1400.00, 'Delayed'),
('EA1103', 2, 4, 1, '2026-11-16 09:35:00', '2026-11-16 15:50:00', 2600.00, 'Completed');



INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType) VALUES

-- Reservation 1
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'eceorenler@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA1011'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA1011'
AND s.SeatNumber = '1A'),
'2026-11-17 09:00:00', 'Confirmed', 'Manual'),

-- Reservation 2
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'yusufcanakgunes@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA5021'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA5021'
AND s.SeatNumber = '2A'),
'2026-11-17 09:30:00', 'Confirmed', 'Manual'),

-- Reservation 3
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'parsordu23@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA6034'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA6034'
AND s.SeatNumber = '16A'),
'2026-11-17 10:00:00', 'Confirmed', 'Automatic'),

-- Reservation 4
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'muallatezakar@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA2045'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA2045'
AND s.SeatNumber = '4A'),
'2026-11-17 10:30:00', 'Confirmed', 'Manual'),

-- Reservation 5
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'iremucur@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA1056'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA1056'
AND s.SeatNumber = '5A'),
'2026-11-17 11:00:00', 'Confirmed', 'Manual'),

-- Reservation 6
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'okanyenice@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA3067'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA3067'
AND s.SeatNumber = '23A'),
'2026-11-17 11:30:00', 'Confirmed', 'Automatic'),

-- Reservation 7
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'mustafatuncel@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA1078'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA1078'
AND s.SeatNumber = '28A'),
'2026-11-17 12:00:00', 'Confirmed', 'Automatic'),

-- Reservation 8
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'cantanyeli@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA8090'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA8090'
AND s.SeatNumber = '2C'),
'2026-11-17 12:30:00', 'Confirmed', 'Manual'),

-- Reservation 9
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'giorgiosmaronidis@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA1103'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA1103'
AND s.SeatNumber = '5C'),
'2026-11-15 09:00:00', 'Confirmed', 'Manual'),

-- Reservation 10
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'yazanmousa@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA1011'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA1011'
AND s.SeatNumber = '12A'),
'2026-11-17 13:00:00', 'Confirmed', 'Automatic'),

-- Reservation 11
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'eceorenler@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA5021'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA5021'
AND s.SeatNumber = '2F'),
'2026-11-17 13:30:00', 'Pending', 'Manual'),

-- Reservation 12
((SELECT p.PassengerID FROM Passengers p
WHERE p.Email = 'yusufcanakgunes@email.com'),
(SELECT f.FlightID FROM Flights f
WHERE f.FlightNumber = 'EA6034'),
(SELECT s.SeatID FROM Seats s
JOIN Flights f ON s.AircraftID = f.AircraftID
WHERE f.FlightNumber = 'EA6034'
AND s.SeatNumber = '3F'),
'2026-11-17 14:00:00', 'Cancelled', 'Manual');


INSERT INTO Payments (ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus) VALUES
(1, 3700.00, '2026-11-17 09:05:00', 'Credit Card', 'Successful'),
(2, 4000.00, '2026-11-17 09:35:00', 'Debit Card', 'Successful'),
(3, 1800.00, '2026-11-17 10:05:00', 'Digital Wallet', 'Successful'),
(4, 10000.00, '2026-11-17 10:35:00', 'Credit Card', 'Successful'),
(5, 18500.00, '2026-11-17 11:05:00', 'Bank Transfer', 'Successful'),
(6, 4200.00, '2026-11-17 11:35:00', 'Debit Card', 'Successful'),
(7, 1600.00, '2026-11-17 12:05:00', 'Digital Wallet', 'Successful'),
(8, 1900.00, '2026-11-17 12:35:00', 'Credit Card', 'Successful'),
(9, 3100.00, '2026-11-15 09:05:00', 'Credit Card', 'Successful'),
(10, 3200.00, '2026-11-17 13:05:00', 'Debit Card', 'Successful'),
(11, 4000.00, '2026-11-17 13:35:00', 'Credit Card', 'Pending'),
(12, 2300.00, '2026-11-17 14:05:00', 'Debit Card', 'Failed');

INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)VALUES
(1, 'EA-2026-000001', '2026-11-17 09:10:00', 3700.00, 'Issued'),
(2, 'EA-2026-000002', '2026-11-17 09:40:00', 4000.00, 'Issued'),
(3, 'EA-2026-000003', '2026-11-17 10:10:00', 1800.00, 'Issued'),
(4, 'EA-2026-000004', '2026-11-17 10:40:00', 10000.00, 'Issued'),
(5, 'EA-2026-000005', '2026-11-17 11:10:00', 18500.00, 'Issued'),
(6, 'EA-2026-000006', '2026-11-17 11:40:00', 4200.00, 'Issued'),
(7, 'EA-2026-000007', '2026-11-17 12:10:00', 1600.00, 'Issued'),
(8, 'EA-2026-000008', '2026-11-17 12:40:00', 1900.00, 'Issued'),
(9, 'EA-2026-000009', '2026-11-15 09:10:00', 3100.00, 'Issued'),
(10, 'EA-2026-000010', '2026-11-17 13:10:00', 3200.00, 'Issued');
