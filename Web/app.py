import csv
import io
import os
from contextlib import contextmanager
from datetime import date

import mysql.connector
from dotenv import load_dotenv
from flask import Flask, Response, flash, redirect, render_template, request, url_for


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "bibliotheca-bonus-secret")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "BibliothecaEventDB"),
}


@contextmanager
def db_cursor(dictionary=True):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def fetch_all(query, params=None):
    with db_cursor() as (_, cursor):
        cursor.execute(query, params or ())
        return cursor.fetchall()


def fetch_one(query, params=None):
    with db_cursor() as (_, cursor):
        cursor.execute(query, params or ())
        return cursor.fetchone()


def run_query(query, params=None):
    with db_cursor() as (_, cursor):
        cursor.execute(query, params or ())


def next_id(table, column):
    row = fetch_one(f"SELECT COALESCE(MAX({column}), 0) + 1 AS NextID FROM {table}")
    return row["NextID"]


def html_time(value):
    if value is None:
        return ""
    parts = str(value).split(":")
    return f"{parts[0].zfill(2)}:{parts[1].zfill(2)}" if len(parts) >= 2 else str(value)


@app.context_processor
def inject_helpers():
    return {"html_time": html_time}


def delete_registration(cursor, registration_id):
    cursor.execute("DELETE FROM REGISTRATION_TICKET WHERE RegistrationID = %s", (registration_id,))
    cursor.execute("DELETE FROM REGISTRATION WHERE RegistrationID = %s", (registration_id,))


def delete_event(cursor, event_id):
    cursor.execute("SELECT RegistrationID FROM REGISTRATION WHERE EventID = %s", (event_id,))
    for row in cursor.fetchall():
        delete_registration(cursor, row["RegistrationID"])
    cursor.execute("DELETE FROM TICKET WHERE EventID = %s", (event_id,))
    cursor.execute("DELETE FROM EVENT WHERE EventID = %s", (event_id,))


def rows_to_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    if rows:
        writer.writerow(rows[0].keys())
        for row in rows:
            writer.writerow(row.values())
    return output.getvalue()


def rows_to_excel_html(rows, title):
    headers = rows[0].keys() if rows else []
    body = ["<html><head><meta charset='utf-8'></head><body>"]
    body.append(f"<h2>{title}</h2><table border='1'>")
    body.append("<tr>" + "".join(f"<th>{header}</th>" for header in headers) + "</tr>")
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{value}</td>" for value in row.values()) + "</tr>")
    body.append("</table></body></html>")
    return "".join(body)


def schema_hints():
    rows = fetch_all(
        """
        SELECT TABLE_NAME, COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME, ORDINAL_POSITION
        """,
        (DB_CONFIG["database"],),
    )
    result = {}
    for row in rows:
        result.setdefault(row["TABLE_NAME"], []).append(row["COLUMN_NAME"])
    return result


def safe_read_query(query):
    cleaned = query.strip().rstrip(";")
    if not cleaned or ";" in cleaned:
        return False
    first_word = cleaned.split(None, 1)[0].lower()
    return first_word in {"select", "show", "describe", "desc", "explain"}


def report_rows(report):
    return fetch_all(f"SELECT * FROM {report['view']} ORDER BY {report['order']}")


def dashboard_counts():
    tables = {
        "events": "EVENT",
        "attendees": "ATTENDEE",
        "registrations": "REGISTRATION",
        "payments": "PAYMENT",
    }
    return {key: fetch_one(f"SELECT COUNT(*) AS value FROM {table}")["value"] for key, table in tables.items()}


@app.route("/")
def dashboard():
    counts = dashboard_counts()
    events = fetch_all("SELECT * FROM vw_event_details ORDER BY EventDate, EventTime LIMIT 6")
    payment_total = fetch_one("SELECT COALESCE(SUM(Amount), 0) AS TotalAmount FROM PAYMENT")["TotalAmount"]
    organizers = fetch_all("SELECT OrganizerID, Name FROM ORGANIZER ORDER BY Name")
    venues = fetch_all("SELECT VenueID, VenueName FROM VENUE ORDER BY VenueName")
    return render_template(
        "dashboard.html",
        title="Dashboard",
        counts=counts,
        events=events,
        payment_total=payment_total,
        organizers=organizers,
        venues=venues,
    )


@app.route("/organizers", methods=["GET", "POST"])
def organizers():
    edit_id = request.args.get("edit", type=int)
    if request.method == "POST":
        try:
            if request.form.get("edit_id"):
                run_query(
                    "UPDATE ORGANIZER SET Name=%s, PhoneNumber=%s, City=%s, Street=%s WHERE OrganizerID=%s",
                    (request.form["name"], request.form["phone"], request.form["city"], request.form["street"], request.form["edit_id"]),
                )
                flash("Organizer updated successfully.", "success")
            else:
                run_query(
                    "INSERT INTO ORGANIZER (OrganizerID, Name, PhoneNumber, City, Street) VALUES (%s,%s,%s,%s,%s)",
                    (next_id("ORGANIZER", "OrganizerID"), request.form["name"], request.form["phone"], request.form["city"], request.form["street"]),
                )
                flash("Organizer added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save organizer: {exc}", "error")
        return redirect(url_for("organizers"))
    rows = fetch_all("SELECT * FROM ORGANIZER ORDER BY OrganizerID ASC")
    edit_item = fetch_one("SELECT * FROM ORGANIZER WHERE OrganizerID=%s", (edit_id,)) if edit_id else None
    return render_template("crud.html", title="Organizers", form_type="organizer", rows=rows, edit_item=edit_item)


@app.route("/organizers/<int:item_id>/delete", methods=["POST"])
def delete_organizer_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            cursor.execute("SELECT EventID FROM EVENT WHERE OrganizerID=%s", (item_id,))
            for row in cursor.fetchall():
                delete_event(cursor, row["EventID"])
            cursor.execute("DELETE FROM ORGANIZER WHERE OrganizerID=%s", (item_id,))
        flash("Organizer deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete organizer: {exc}", "error")
    return redirect(url_for("organizers"))


@app.route("/venues", methods=["GET", "POST"])
def venues():
    edit_id = request.args.get("edit", type=int)
    if request.method == "POST":
        try:
            if request.form.get("edit_id"):
                run_query(
                    "UPDATE VENUE SET VenueName=%s, Location=%s, Capacity=%s WHERE VenueID=%s",
                    (request.form["venue_name"], request.form["location"], request.form["capacity"], request.form["edit_id"]),
                )
                flash("Venue updated successfully.", "success")
            else:
                run_query(
                    "INSERT INTO VENUE (VenueID, VenueName, Location, Capacity) VALUES (%s,%s,%s,%s)",
                    (next_id("VENUE", "VenueID"), request.form["venue_name"], request.form["location"], request.form["capacity"]),
                )
                flash("Venue added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save venue: {exc}", "error")
        return redirect(url_for("venues"))
    rows = fetch_all("SELECT * FROM VENUE ORDER BY VenueID ASC")
    edit_item = fetch_one("SELECT * FROM VENUE WHERE VenueID=%s", (edit_id,)) if edit_id else None
    return render_template("crud.html", title="Venues", form_type="venue", rows=rows, edit_item=edit_item)


@app.route("/venues/<int:item_id>/delete", methods=["POST"])
def delete_venue_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            cursor.execute("SELECT EventID FROM EVENT WHERE VenueID=%s", (item_id,))
            for row in cursor.fetchall():
                delete_event(cursor, row["EventID"])
            cursor.execute("DELETE FROM VENUE WHERE VenueID=%s", (item_id,))
        flash("Venue deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete venue: {exc}", "error")
    return redirect(url_for("venues"))


@app.route("/events", methods=["GET", "POST"])
def events():
    edit_id = request.args.get("edit", type=int)
    organizers_list = fetch_all("SELECT OrganizerID, Name FROM ORGANIZER ORDER BY Name")
    venues_list = fetch_all("SELECT VenueID, VenueName FROM VENUE ORDER BY VenueName")
    if request.method == "POST":
        try:
            params = (
                request.form["title"],
                request.form["event_date"],
                request.form["event_time"],
                request.form["description"],
                request.form["organizer_id"],
                request.form["venue_id"],
            )
            if request.form.get("edit_id"):
                run_query(
                    "UPDATE EVENT SET Title=%s, EventDate=%s, EventTime=%s, Description=%s, OrganizerID=%s, VenueID=%s WHERE EventID=%s",
                    (*params, request.form["edit_id"]),
                )
                flash("Event updated successfully.", "success")
            else:
                run_query(
                    "INSERT INTO EVENT (EventID, Title, EventDate, EventTime, Description, OrganizerID, VenueID) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (next_id("EVENT", "EventID"), *params),
                )
                flash("Event added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save event: {exc}", "error")
        return redirect(url_for(request.form.get("next") or "events"))
    rows = fetch_all("SELECT * FROM vw_event_details ORDER BY EventID ASC")
    edit_item = fetch_one("SELECT * FROM EVENT WHERE EventID=%s", (edit_id,)) if edit_id else None
    return render_template("crud.html", title="Events", form_type="event", rows=rows, edit_item=edit_item, organizers=organizers_list, venues=venues_list)


@app.route("/events/<int:item_id>/delete", methods=["POST"])
def delete_event_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            delete_event(cursor, item_id)
        flash("Event deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete event: {exc}", "error")
    return redirect(url_for("events"))


@app.route("/attendees", methods=["GET", "POST"])
def attendees():
    edit_id = request.args.get("edit", type=int)
    if request.method == "POST":
        try:
            if request.form.get("edit_id"):
                run_query(
                    "UPDATE ATTENDEE SET Name=%s, Email=%s, PhoneNumber=%s WHERE AttendeeID=%s",
                    (request.form["name"], request.form["email"], request.form["phone"], request.form["edit_id"]),
                )
                flash("Attendee updated successfully.", "success")
            else:
                run_query(
                    "INSERT INTO ATTENDEE (AttendeeID, Name, Email, PhoneNumber) VALUES (%s,%s,%s,%s)",
                    (next_id("ATTENDEE", "AttendeeID"), request.form["name"], request.form["email"], request.form["phone"]),
                )
                flash("Attendee added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save attendee: {exc}", "error")
        return redirect(url_for("attendees"))
    rows = fetch_all("SELECT * FROM ATTENDEE ORDER BY AttendeeID ASC")
    edit_item = fetch_one("SELECT * FROM ATTENDEE WHERE AttendeeID=%s", (edit_id,)) if edit_id else None
    return render_template("crud.html", title="Attendees", form_type="attendee", rows=rows, edit_item=edit_item)


@app.route("/attendees/<int:item_id>/delete", methods=["POST"])
def delete_attendee_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            cursor.execute("SELECT RegistrationID FROM REGISTRATION WHERE AttendeeID=%s", (item_id,))
            for row in cursor.fetchall():
                delete_registration(cursor, row["RegistrationID"])
            cursor.execute("DELETE FROM ATTENDEE WHERE AttendeeID=%s", (item_id,))
        flash("Attendee deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete attendee: {exc}", "error")
    return redirect(url_for("attendees"))


@app.route("/payments", methods=["GET", "POST"])
def payments():
    edit_id = request.args.get("edit", type=int)
    if request.method == "POST":
        try:
            params = (request.form["amount"], request.form["payment_date"], request.form["payment_status"], request.form["payment_method"])
            if request.form.get("edit_id"):
                run_query("UPDATE PAYMENT SET Amount=%s, PaymentDate=%s, PaymentStatus=%s, PaymentMethod=%s WHERE PaymentID=%s", (*params, request.form["edit_id"]))
                flash("Payment updated successfully.", "success")
            else:
                run_query("INSERT INTO PAYMENT (PaymentID, Amount, PaymentDate, PaymentStatus, PaymentMethod) VALUES (%s,%s,%s,%s,%s)", (next_id("PAYMENT", "PaymentID"), *params))
                flash("Payment added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save payment: {exc}", "error")
        return redirect(url_for("payments"))
    rows = fetch_all("SELECT * FROM PAYMENT ORDER BY PaymentID ASC")
    edit_item = fetch_one("SELECT * FROM PAYMENT WHERE PaymentID=%s", (edit_id,)) if edit_id else None
    return render_template("crud.html", title="Payments", form_type="payment", rows=rows, edit_item=edit_item)


@app.route("/payments/<int:item_id>/delete", methods=["POST"])
def delete_payment_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            cursor.execute("SELECT RegistrationID FROM REGISTRATION WHERE PaymentID=%s", (item_id,))
            for row in cursor.fetchall():
                delete_registration(cursor, row["RegistrationID"])
            cursor.execute("DELETE FROM PAYMENT WHERE PaymentID=%s", (item_id,))
        flash("Payment deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete payment: {exc}", "error")
    return redirect(url_for("payments"))


@app.route("/register", methods=["GET", "POST"])
def register_attendee():
    edit_id = request.args.get("edit", type=int)
    attendees_list = fetch_all("SELECT AttendeeID, Name FROM ATTENDEE ORDER BY Name")
    events_list = fetch_all("SELECT EventID, Title FROM EVENT ORDER BY EventDate, EventTime")
    tickets = fetch_all("SELECT TicketID, TicketType, Price, EventID FROM TICKET ORDER BY EventID, TicketType")
    payments_list = fetch_all(
        """
        SELECT P.PaymentID, P.Amount, P.PaymentStatus
        FROM PAYMENT P
        LEFT JOIN REGISTRATION R ON P.PaymentID = R.PaymentID
        WHERE R.PaymentID IS NULL OR R.RegistrationID = %s
        ORDER BY P.PaymentID DESC
        """,
        (edit_id or 0,),
    )
    if request.method == "POST":
        try:
            ticket = fetch_one("SELECT EventID FROM TICKET WHERE TicketID=%s", (request.form["ticket_id"],))
            if not ticket or str(ticket["EventID"]) != request.form["event_id"]:
                raise ValueError("Selected ticket must belong to the selected event.")
            registration_id = request.form.get("edit_id") or next_id("REGISTRATION", "RegistrationID")
            with db_cursor() as (_, cursor):
                if request.form.get("edit_id"):
                    cursor.execute(
                        "UPDATE REGISTRATION SET RegistrationDate=%s, Status=%s, AttendeeID=%s, EventID=%s, PaymentID=%s WHERE RegistrationID=%s",
                        (request.form["registration_date"], request.form["status"], request.form["attendee_id"], request.form["event_id"], request.form["payment_id"], registration_id),
                    )
                    cursor.execute("UPDATE REGISTRATION_TICKET SET TicketID=%s WHERE RegistrationID=%s", (request.form["ticket_id"], registration_id))
                    flash("Registration updated successfully.", "success")
                else:
                    cursor.execute(
                        "INSERT INTO REGISTRATION (RegistrationID, RegistrationDate, Status, AttendeeID, EventID, PaymentID) VALUES (%s,%s,%s,%s,%s,%s)",
                        (registration_id, request.form["registration_date"], request.form["status"], request.form["attendee_id"], request.form["event_id"], request.form["payment_id"]),
                    )
                    cursor.execute("INSERT INTO REGISTRATION_TICKET (RegistrationID, TicketID) VALUES (%s,%s)", (registration_id, request.form["ticket_id"]))
                    flash("Registration added successfully.", "success")
        except Exception as exc:
            flash(f"Could not save registration: {exc}", "error")
        return redirect(url_for("register_attendee"))
    rows = fetch_all("SELECT * FROM vw_registration_details ORDER BY RegistrationID ASC")
    edit_item = fetch_one(
        """
        SELECT R.*, RT.TicketID
        FROM REGISTRATION R
        JOIN REGISTRATION_TICKET RT ON R.RegistrationID = RT.RegistrationID
        WHERE R.RegistrationID=%s
        """,
        (edit_id,),
    ) if edit_id else None
    return render_template("register.html", title="Register Attendee", rows=rows, edit_item=edit_item, attendees=attendees_list, events=events_list, tickets=tickets, payments=payments_list, today=date.today().isoformat())


@app.route("/register/<int:item_id>/delete", methods=["POST"])
def delete_registration_route(item_id):
    try:
        with db_cursor() as (_, cursor):
            delete_registration(cursor, item_id)
        flash("Registration deleted successfully.", "success")
    except Exception as exc:
        flash(f"Could not delete registration: {exc}", "error")
    return redirect(url_for("register_attendee"))


REPORTS = {
    "events": {"title": "Events Report", "view": "vw_event_details", "order": "EventDate DESC, EventTime DESC"},
    "registrations": {"title": "Registrations Report", "view": "vw_registration_details", "order": "RegistrationDate DESC, RegistrationID DESC"},
    "payments": {"title": "Payments Report", "view": "vw_payment_status_report", "order": "PaymentDate DESC, PaymentID DESC"},
    "confirmed-bookings": {"title": "Confirmed Bookings Report", "view": "vw_confirmed_bookings_per_event", "order": "ConfirmedBookings DESC, EventDate DESC"},
}


@app.route("/reports")
def reports_home():
    return redirect(url_for("report_page", report_key="events"))


@app.route("/reports/<report_key>")
def report_page(report_key):
    report = REPORTS.get(report_key)
    if not report:
        return redirect(url_for("reports_home"))
    return render_template("report.html", title=report["title"], report_key=report_key, report=report, reports=REPORTS, rows=report_rows(report))


@app.route("/export/<report_key>")
def export_report(report_key):
    report = REPORTS.get(report_key)
    if not report:
        return redirect(url_for("reports_home"))
    rows = report_rows(report)
    return Response(rows_to_csv(rows), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename={report_key}_report.csv"})


@app.route("/export/<report_key>/excel")
def export_excel(report_key):
    report = REPORTS.get(report_key)
    if not report:
        return redirect(url_for("reports_home"))
    rows = report_rows(report)
    return Response(rows_to_excel_html(rows, report["title"]), mimetype="application/vnd.ms-excel", headers={"Content-Disposition": f"attachment; filename={report_key}_report.xls"})


@app.route("/reports/<report_key>/print")
def print_report(report_key):
    report = REPORTS.get(report_key)
    if not report:
        return redirect(url_for("reports_home"))
    return render_template("print_report.html", title=report["title"], report=report, rows=report_rows(report))


@app.route("/query", methods=["GET", "POST"])
@app.route("/quire", methods=["GET", "POST"])
def query_lab():
    sql_query = request.form.get("sql_query", "SELECT * FROM ATTENDEE\nORDER BY AttendeeID ASC")
    rows = []
    executed = False
    if request.method == "POST":
        executed = True
        try:
            if not safe_read_query(sql_query):
                raise ValueError("Only SELECT, SHOW, DESCRIBE, DESC, and EXPLAIN are allowed.")
            with db_cursor() as (_, cursor):
                cursor.execute(sql_query.strip().rstrip(";"))
                rows = cursor.fetchall()
            flash(f"Query executed successfully. {len(rows)} row(s) returned.", "success")
        except Exception as exc:
            flash(f"Query failed: {exc}", "error")
    return render_template("query_lab.html", title="Query Lab", sql_query=sql_query, rows=rows, executed=executed, schema_hints=schema_hints())


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        table = request.form.get("table")
        uploaded = request.files.get("csv_file")
        if not uploaded or uploaded.filename == "":
            flash("Please choose a CSV file.", "error")
            return redirect(url_for("upload"))
        try:
            text = uploaded.stream.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(text))
            inserted = 0
            with db_cursor() as (_, cursor):
                attendee_id = next_id("ATTENDEE", "AttendeeID")
                venue_id = next_id("VENUE", "VenueID")
                for row in reader:
                    if table == "attendees":
                        cursor.execute("INSERT INTO ATTENDEE (AttendeeID, Name, Email, PhoneNumber) VALUES (%s,%s,%s,%s)", (attendee_id, row["Name"], row["Email"], row["PhoneNumber"]))
                        attendee_id += 1
                    elif table == "venues":
                        cursor.execute("INSERT INTO VENUE (VenueID, VenueName, Location, Capacity) VALUES (%s,%s,%s,%s)", (venue_id, row["VenueName"], row["Location"], row["Capacity"]))
                        venue_id += 1
                    inserted += 1
            flash(f"Uploaded {inserted} rows successfully.", "success")
        except Exception as exc:
            flash(f"Upload failed: {exc}", "error")
        return redirect(url_for("upload"))
    return render_template("upload.html", title="Upload Export", reports=REPORTS)


@app.errorhandler(mysql.connector.Error)
def handle_db_error(error):
    return render_template("error.html", title="Database Error", message="Database connection failed. Check MySQL, .env, and SQL setup.", details=str(error)), 500


if __name__ == "__main__":
    app.run(debug=True)
