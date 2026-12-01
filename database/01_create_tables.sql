-- 01: Database and table creation
CREATE DATABASE IF NOT EXISTS airline_reservation_db;
USE airline_reservation_db;

CREATE TABLE Passengers(
    PassengerID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(50) NOT NULL,
    Surname VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Phone VARCHAR(20) NULL,
    DateOfBirth DATE NOT NULL
);

CREATE TABLE Airports(
    AirportID INT AUTO_INCREMENT PRIMARY KEY,
    AirportCode VARCHAR(10) NOT NULL UNIQUE,
    AirportName VARCHAR(100) NOT NULL,
    City VARCHAR(50) NOT NULL,
    Country VARCHAR(50) NOT NULL
);

CREATE TABLE Aircraft(
    AircraftID INT AUTO_INCREMENT PRIMARY KEY,
    RegistrationNumber VARCHAR(30) NOT NULL UNIQUE,
    Model VARCHAR(50) NOT NULL,
    Capacity INT NOT NULL,
    AircraftStatus VARCHAR(20) NOT NULL
);

CREATE TABLE Seats(
    SeatID INT AUTO_INCREMENT PRIMARY KEY,
    AircraftID INT NOT NULL,
    SeatNumber VARCHAR(10) NOT NULL,
    SeatClass VARCHAR(20) NOT NULL,
    SeatType VARCHAR(20) NOT NULL,
    SelectionFee DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (AircraftID) REFERENCES Aircraft(AircraftID),
    UNIQUE (AircraftID, SeatNumber)
);

CREATE TABLE Flights (
    FlightID INT AUTO_INCREMENT PRIMARY KEY,
    FlightNumber VARCHAR(20) NOT NULL,
    AircraftID INT NOT NULL,
    DepartureAirportID INT NOT NULL,
    ArrivalAirportID INT NOT NULL,
    DepartureDateTime DATETIME NOT NULL,
    ArrivalDateTime DATETIME NOT NULL,
    BasePrice DECIMAL(10,2) NOT NULL,
    FlightStatus VARCHAR(20) NOT NULL,
    FOREIGN KEY (AircraftID) REFERENCES Aircraft(AircraftID),
    FOREIGN KEY (DepartureAirportID) REFERENCES Airports(AirportID),
    FOREIGN KEY (ArrivalAirportID) REFERENCES Airports(AirportID)
);

CREATE TABLE Reservations (
    ReservationID INT AUTO_INCREMENT PRIMARY KEY,
    PassengerID INT NOT NULL,
    FlightID INT NOT NULL,
    SeatID INT NOT NULL,
    ReservationDate DATETIME NOT NULL,
    ReservationStatus VARCHAR(20) NOT NULL,
    SeatSelectionType VARCHAR(20) NOT NULL,
    FOREIGN KEY (PassengerID) REFERENCES Passengers(PassengerID),
    FOREIGN KEY (FlightID) REFERENCES Flights(FlightID),
    FOREIGN KEY (SeatID) REFERENCES Seats(SeatID)
);

CREATE TABLE Payments (
    PaymentID INT AUTO_INCREMENT PRIMARY KEY,
    ReservationID INT NOT NULL,
    Amount DECIMAL(10,2) NOT NULL,
    PaymentDate DATETIME NOT NULL,
    PaymentMethod VARCHAR(30) NOT NULL,
    PaymentStatus VARCHAR(20) NOT NULL,
    FOREIGN KEY (ReservationID) REFERENCES Reservations(ReservationID)
);

CREATE TABLE Tickets (
    TicketID INT AUTO_INCREMENT PRIMARY KEY,
    ReservationID INT NOT NULL UNIQUE,
    TicketNumber VARCHAR(30) NOT NULL UNIQUE,
    IssueDate DATETIME NOT NULL,
    FareAmount DECIMAL(10,2) NOT NULL,
    TicketStatus VARCHAR(20) NOT NULL,
    FOREIGN KEY (ReservationID) REFERENCES Reservations(ReservationID)
);
