USE BibliothecaEventDB;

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
