DROP DATABASE IF EXISTS BibliothecaEventDB;
CREATE DATABASE BibliothecaEventDB;
USE BibliothecaEventDB;

CREATE TABLE ORGANIZER (
    OrganizerID INT NOT NULL,
    Name VARCHAR(100) NOT NULL,
    PhoneNumber VARCHAR(20) NOT NULL,
    City VARCHAR(100) NOT NULL,
    Street VARCHAR(150) NOT NULL,
    PRIMARY KEY (OrganizerID)
);

CREATE TABLE VENUE (
    VenueID INT NOT NULL,
    VenueName VARCHAR(150) NOT NULL,
    Location VARCHAR(255) NOT NULL,
    Capacity INT NOT NULL,
    PRIMARY KEY (VenueID)
);

CREATE TABLE ATTENDEE (
    AttendeeID INT NOT NULL,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(150) NOT NULL,
    PhoneNumber VARCHAR(20) NOT NULL,
    PRIMARY KEY (AttendeeID),
    UNIQUE (Email)
);

CREATE TABLE PAYMENT (
    PaymentID INT NOT NULL,
    Amount DECIMAL(10,2) NOT NULL,
    PaymentDate DATE NOT NULL,
    PaymentStatus VARCHAR(50) NOT NULL,
    PaymentMethod VARCHAR(50) NOT NULL,
    PRIMARY KEY (PaymentID)
);

CREATE TABLE EVENT (
    EventID INT NOT NULL,
    Title VARCHAR(200) NOT NULL,
    EventDate DATE NOT NULL,
    EventTime TIME NOT NULL,
    Description TEXT,
    OrganizerID INT NOT NULL,
    VenueID INT NOT NULL,
    PRIMARY KEY (EventID),
    FOREIGN KEY (OrganizerID) REFERENCES ORGANIZER (OrganizerID),
    FOREIGN KEY (VenueID) REFERENCES VENUE (VenueID)
);

CREATE TABLE TICKET (
    TicketID INT NOT NULL,
    TicketType VARCHAR(100) NOT NULL,
    Price DECIMAL(10,2) NOT NULL,
    EventID INT NOT NULL,
    PRIMARY KEY (TicketID),
    FOREIGN KEY (EventID) REFERENCES EVENT (EventID)
);

CREATE TABLE REGISTRATION (
    RegistrationID INT NOT NULL,
    RegistrationDate DATE NOT NULL,
    Status VARCHAR(20) NOT NULL,
    AttendeeID INT NOT NULL,
    EventID INT NOT NULL,
    PaymentID INT NOT NULL,
    PRIMARY KEY (RegistrationID),
    FOREIGN KEY (AttendeeID) REFERENCES ATTENDEE (AttendeeID),
    FOREIGN KEY (EventID) REFERENCES EVENT (EventID),
    FOREIGN KEY (PaymentID) REFERENCES PAYMENT (PaymentID),
    UNIQUE (PaymentID)
);

CREATE TABLE REGISTRATION_TICKET (
    RegistrationID INT NOT NULL,
    TicketID INT NOT NULL,
    PRIMARY KEY (RegistrationID, TicketID),
    FOREIGN KEY (RegistrationID) REFERENCES REGISTRATION (RegistrationID),
    FOREIGN KEY (TicketID) REFERENCES TICKET (TicketID)
);

INSERT INTO ORGANIZER (OrganizerID, Name, PhoneNumber, City, Street) VALUES
(1, 'Dr. Layla Hassan', '01001234567', 'Alexandria', '15 Corniche Road'),
(2, 'Mr. Karim Mansour', '01012345678', 'Alexandria', '7 El-Horeya Street'),
(3, 'Ms. Nadia El-Sayed', '01023456789', 'Alexandria', '22 Fouad Street'),
(4, 'Dr. Omar Farouk', '01034567890', 'Cairo', '10 Tahrir Square'),
(5, 'Ms. Sara Abdel-Aziz', '01045678901', 'Alexandria', '5 Bibliotheca Ave');

INSERT INTO VENUE (VenueID, VenueName, Location, Capacity) VALUES
(1, 'Main Conference Hall', 'Ground Floor, East Wing, Bibliotheca Alexandrina', 800),
(2, 'Small Theatre', 'Level 2, South Wing, Bibliotheca Alexandrina', 200),
(3, 'Multipurpose Hall', 'Level 1, West Wing, Bibliotheca Alexandrina', 400),
(4, 'Outdoor Amphitheatre', 'North Garden, Bibliotheca Alexandrina Complex', 1000),
(5, 'Seminar Room A', 'Level 3, Research Block, Bibliotheca Alexandrina', 50);

INSERT INTO ATTENDEE (AttendeeID, Name, Email, PhoneNumber) VALUES
(1, 'Ahmed Ali', 'ahmed.ali@gmail.com', '01111111111'),
(2, 'Mona Ibrahim', 'mona.ibrahim@yahoo.com', '01222222222'),
(3, 'Khaled Samir', 'khaled.samir@hotmail.com', '01333333333'),
(4, 'Nour Farid', 'nour.farid@outlook.com', '01444444444'),
(5, 'Tarek Mostafa', 'tarek.mostafa@gmail.com', '01555555555'),
(6, 'Hana Youssef', 'hana.youssef@gmail.com', '01666666666'),
(7, 'Ramy Zaki', 'ramy.zaki@yahoo.com', '01777777777'),
(8, 'Salma Adel', 'salma.adel@uni.edu.eg', '01888888888');

INSERT INTO PAYMENT (PaymentID, Amount, PaymentDate, PaymentStatus, PaymentMethod) VALUES
(1, 0.00, '2025-03-01', 'Paid', 'Cash'),
(2, 250.00, '2025-03-05', 'Paid', 'Credit Card'),
(3, 50.00, '2025-03-10', 'Paid', 'Cash'),
(4, 100.00, '2025-03-12', 'Pending', 'Bank Transfer'),
(5, 150.00, '2025-03-15', 'Paid', 'Credit Card'),
(6, 0.00, '2025-04-01', 'Paid', 'Cash'),
(7, 250.00, '2025-04-05', 'Cancelled', 'Credit Card'),
(8, 400.00, '2025-04-10', 'Paid', 'Bank Transfer');

INSERT INTO EVENT (EventID, Title, EventDate, EventTime, Description, OrganizerID, VenueID) VALUES
(1, 'International Science Symposium', '2025-04-20', '09:00:00', 'Annual gathering of scientists and researchers from across the Arab world.', 2, 1),
(2, 'Book Fair Opening Ceremony', '2025-04-21', '10:00:00', 'Launch of the annual Bibliotheca Alexandrina Book Fair.', 1, 3),
(3, 'Classical Music Concert', '2025-04-22', '18:00:00', 'An evening of classical music by the Alexandria Philharmonic Orchestra.', 3, 2),
(4, 'Educational Workshop: Data Science', '2025-04-25', '11:00:00', 'Hands-on workshop introducing data science and machine learning basics.', 5, 5),
(5, 'Arabic Literature Forum', '2025-04-26', '14:00:00', 'Panel discussion on contemporary Arabic literature and poetry.', 4, 2),
(6, 'Open-Air Cultural Festival', '2025-05-01', '17:00:00', 'A public outdoor festival celebrating Egyptian heritage and visual arts.', 1, 4);

INSERT INTO TICKET (TicketID, TicketType, Price, EventID) VALUES
(1, 'General Admission', 0.00, 2),
(2, 'VIP', 250.00, 1),
(3, 'Student', 50.00, 4),
(4, 'Academic', 100.00, 1),
(5, 'Standard', 150.00, 3),
(6, 'Group', 400.00, 6),
(7, 'VIP', 250.00, 5),
(8, 'VIP', 200.00, 2);

INSERT INTO REGISTRATION (RegistrationID, RegistrationDate, Status, AttendeeID, EventID, PaymentID) VALUES
(1, '2025-03-01', 'Confirmed', 1, 1, 1),
(2, '2025-03-05', 'Confirmed', 2, 1, 4),
(3, '2025-03-05', 'Confirmed', 3, 1, 2),
(4, '2025-03-10', 'Confirmed', 4, 2, 6),
(5, '2025-03-12', 'Confirmed', 5, 3, 5),
(6, '2025-03-15', 'Confirmed', 6, 4, 3),
(7, '2025-04-05', 'Cancelled', 7, 5, 7),
(8, '2025-04-10', 'Confirmed', 8, 6, 8);

INSERT INTO REGISTRATION_TICKET (RegistrationID, TicketID) VALUES
(1, 4),
(2, 2),
(3, 2),
(4, 1),
(5, 5),
(6, 3),
(7, 7),
(8, 6);

CREATE OR REPLACE VIEW vw_event_details AS
SELECT
    E.EventID,
    E.Title AS EventTitle,
    E.EventDate,
    E.EventTime,
    E.Description,
    E.OrganizerID,
    O.Name AS OrganizerName,
    E.VenueID,
    V.VenueName,
    V.Location AS VenueLocation,
    V.Capacity AS VenueCapacity
FROM EVENT E
JOIN ORGANIZER O ON E.OrganizerID = O.OrganizerID
JOIN VENUE V ON E.VenueID = V.VenueID;

CREATE OR REPLACE VIEW vw_registration_details AS
SELECT
    R.RegistrationID,
    R.RegistrationDate,
    R.Status AS RegistrationStatus,
    A.AttendeeID,
    A.Name AS AttendeeName,
    A.Email AS AttendeeEmail,
    E.EventID,
    E.Title AS EventTitle,
    T.TicketID,
    T.TicketType,
    T.Price AS TicketPrice,
    P.PaymentID,
    P.Amount AS AmountPaid,
    P.PaymentStatus,
    P.PaymentMethod
FROM REGISTRATION R
JOIN ATTENDEE A ON R.AttendeeID = A.AttendeeID
JOIN EVENT E ON R.EventID = E.EventID
JOIN REGISTRATION_TICKET RT ON R.RegistrationID = RT.RegistrationID
JOIN TICKET T ON RT.TicketID = T.TicketID
JOIN PAYMENT P ON R.PaymentID = P.PaymentID;

CREATE OR REPLACE VIEW vw_payment_status_report AS
SELECT
    P.PaymentID,
    P.Amount,
    P.PaymentDate,
    P.PaymentStatus,
    P.PaymentMethod,
    R.RegistrationID,
    A.Name AS AttendeeName,
    E.Title AS EventTitle
FROM PAYMENT P
LEFT JOIN REGISTRATION R ON P.PaymentID = R.PaymentID
LEFT JOIN ATTENDEE A ON R.AttendeeID = A.AttendeeID
LEFT JOIN EVENT E ON R.EventID = E.EventID;

CREATE OR REPLACE VIEW vw_confirmed_bookings_per_event AS
SELECT
    E.EventID,
    E.Title AS EventTitle,
    E.EventDate,
    E.EventTime,
    V.VenueName,
    V.Capacity AS VenueCapacity,
    COUNT(R.RegistrationID) AS ConfirmedBookings
FROM EVENT E
JOIN VENUE V ON E.VenueID = V.VenueID
LEFT JOIN REGISTRATION R
    ON E.EventID = R.EventID
   AND R.Status = 'Confirmed'
GROUP BY E.EventID, E.Title, E.EventDate, E.EventTime, V.VenueName, V.Capacity;
