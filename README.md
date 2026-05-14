# Bibliotheca Alexandrina Event Management System

This repository contains the complete CSE221 Database Systems project for a **Bibliotheca Alexandrina Event Management System**, including the original project phases and the final bonus web application.

The final bonus implementation is a connected web application built with **Python Flask + MySQL + HTML/CSS/JavaScript**. It supports CRUD operations, reports, SQL views, CSV upload, CSV/Excel export, and a read-only SQL Query Lab.

---



## Project Overview

The system manages events hosted by Bibliotheca Alexandrina. It stores and manages:

- Organizers
- Venues
- Events
- Attendees
- Tickets
- Registrations
- Payments

The database design follows the normalized relational schema from the project phases. The corrected design keeps the many-to-many relationship between `REGISTRATION` and `TICKET` in a separate table called `REGISTRATION_TICKET`.

---

## Screenshots

### Dashboard

![Dashboard](Web/docs/screenshots/dashboard.png)

### Events CRUD Page

![Events CRUD](Web/docs/screenshots/events-crud.png)

### Add/Edit Modal

![Event Modal](Web/docs/screenshots/event-modal.png)

### Query Lab

![Query Lab](Web/docs/screenshots/query-lab.png)

### Reports

![Reports](Web/docs/screenshots/reports.png)

### Upload and Export

![Upload Export](Web/docs/screenshots/upload-export.png)

---

## Repository Structure

```text
Database Project/
├── Phases/
│   ├── CSE221 Database Project.pdf
│   ├── (phase1)-Event Management System.pdf
│   ├── (phase2)-ERD.pdf
│   ├── (phase3)-Event Management System.pdf
│   ├── (phase4)-EventManagementSystem.sql
│   └── (phase5)-Event Management System Final Report.pdf
├── Web/
│   ├── app.py
│   ├── requirements.txt
│   ├── README.md
│   ├── .env.example
│   ├── sql/
│   ├── templates/
│   ├── static/
│   ├── docs/screenshots/
│   ├── sample_attendees.csv
│   └── sample_venues.csv
├── .gitignore
└── README.md
```

---

## Phases Folder

The `Phases` folder contains the original academic project deliverables.

### `CSE221 Database Project.pdf`

This is the original project description and requirements document. It defines the general database project expectations and the bonus work options, such as:

- SQL views
- Forms
- Reports
- Upload/export
- Connected website
- Video/demo material

### `(phase1)-Event Management System.pdf`

This file contains the business rules and requirements for the event management system. It describes the main entities, expected system behavior, and the real-world rules that guide the database design.

### `(phase2)-ERD.pdf`

This file contains the Entity Relationship Diagram. It visually represents the system entities and relationships, including organizers, venues, events, attendees, registrations, tickets, and payments.

### `(phase3)-Event Management System.pdf`

This file contains the normalized relational schema. It converts the ERD into relational tables and defines the normalized structure used by the SQL implementation.

Important correction:

- `REGISTRATION_TICKET` is used as a separate relationship table.
- `TicketID` should not be stored directly inside `REGISTRATION`.

### `(phase4)-EventManagementSystem.sql`

This is the original SQL implementation from Phase 4. It includes table creation, sample inserts, and example queries.

The bonus web app uses a corrected and extended SQL script inside:

```text
Web/sql/final_corrected_with_views.sql
```

### `(phase5)-Event Management System Final Report.pdf`

This is the final report for the database project. It summarizes the design, implementation, and project outcome.

---

## Web Folder

The `Web` folder contains the final bonus web application.

### `Web/app.py`

Main Flask backend file.

Responsibilities:

- Connects to MySQL using `.env`
- Defines all website routes
- Handles CRUD operations
- Handles report pages
- Handles CSV upload
- Handles CSV/Excel export
- Handles Query Lab execution
- Handles database errors

Main routes:

```text
/                         Dashboard
/organizers               Organizer CRUD
/venues                   Venue CRUD
/events                   Event CRUD
/attendees                Attendee CRUD
/payments                 Payment CRUD
/register                 Registration CRUD
/reports                  Reports home
/reports/events           Events report
/reports/registrations    Registrations report
/reports/payments         Payments report
/reports/confirmed-bookings Confirmed bookings report
/query                    Query Lab
/quire                    Query Lab alias
/upload                   Upload/export page
```

### `Web/requirements.txt`

Python dependencies required to run the Flask app:

```text
Flask==3.0.3
mysql-connector-python==9.0.0
python-dotenv==1.0.1
```

### `Web/.env.example`

Example environment configuration file.

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=BibliothecaEventDB
FLASK_SECRET_KEY=change-this-secret
```

Create a real `.env` file from it and add your local MySQL password.

### `Web/.env`

Local environment file used by the app.

This file stores local database credentials. It should not be uploaded to GitHub because it may contain a password.

### `Web/README.md`

A shorter setup guide focused on running the web app locally, especially on Windows.

### `Web/sample_attendees.csv`

Sample CSV file for uploading attendees.

Expected format:

```csv
Name,Email,PhoneNumber
Ali Hassan,ali@example.com,01000000000
```

### `Web/sample_venues.csv`

Sample CSV file for uploading venues.

Expected format:

```csv
VenueName,Location,Capacity
Lecture Hall B,Level 2,120
```

---

## Web/sql Folder

### `Web/sql/final_corrected_with_views.sql`

Complete SQL setup script.

It performs the following:

- Drops the existing `BibliothecaEventDB` database if it exists
- Creates `BibliothecaEventDB`
- Creates all normalized tables
- Creates primary keys and foreign keys
- Inserts sample data
- Creates bonus SQL views

Important:

This file starts with:

```sql
DROP DATABASE IF EXISTS BibliothecaEventDB;
```

Only run it when you want to create the database from scratch. Running it again will delete existing data and reload the sample data.

### `Web/sql/bonus_views.sql`

Contains only the SQL views used for reports.

Views included:

- `vw_event_details`
- `vw_registration_details`
- `vw_payment_status_report`
- `vw_confirmed_bookings_per_event`

Use this file if the database already exists and you only want to recreate/update the report views.

---

## Web/templates Folder

This folder contains the Flask/Jinja HTML templates.

### `base.html`

Main layout file. It contains:

- Sidebar navigation
- Header/topbar
- Flash messages
- CSS and JavaScript includes
- Shared page structure

### `dashboard.html`

Dashboard page with:

- Summary cards
- Events preview
- Quick actions
- Visual branding card

### `crud.html`

Reusable CRUD template for:

- Organizers
- Venues
- Events
- Attendees
- Payments

It displays a table and uses modal popups for add/edit forms.

### `register.html`

Registration CRUD page.

It allows the user to:

- Select attendee
- Select event
- Select ticket
- Select unused payment
- Create/update/delete registrations

### `report.html`

Report page template. It displays data from SQL views and provides:

- CSV export
- Excel export
- Print/PDF view

### `query_lab.html`

Read-only SQL Query Lab.

Allowed commands:

```sql
SELECT
SHOW
DESCRIBE
DESC
EXPLAIN
```

Blocked commands include destructive or write commands such as:

```sql
INSERT
UPDATE
DELETE
DROP
ALTER
```

### `upload.html`

CSV upload and report export page.

Supports upload for:

- Attendees
- Venues

### `print_report.html`

Printer-friendly report view used for browser print or PDF export.

### `error.html`

Error page used mainly for database connection errors.

### `templates/macros/icons.html`

Reusable SVG icon macros used across buttons, sidebar navigation, cards, and tables.

### `templates/partials/table.html`

Reusable table partial used by CRUD pages, reports, Query Lab results, and dashboard tables.

---

## Web/static Folder

### `Web/static/css/styles.css`

Main stylesheet for the web app.

It controls:

- Sidebar
- Dashboard
- Cards
- Tables
- Buttons
- Forms
- Modals
- Query Lab
- Reports
- Responsive layout

### `Web/static/js/app.js`

JavaScript for modal behavior.

It opens and closes add/edit modal dialogs.

### `Web/static/img/ba-logo.png`

Bibliotheca Alexandrina logo image used in the sidebar.

### `Web/static/img/library-line.png`

Library illustration image used in the sidebar and dashboard visual card.

---

## Web/docs/screenshots Folder

Contains screenshots used in this README:

- `dashboard.png`
- `events-crud.png`
- `event-modal.png`
- `query-lab.png`
- `reports.png`
- `upload-export.png`

These screenshots show the current UI state of the bonus web app.

---

## Database Tables

Main tables:

- `ORGANIZER`
- `VENUE`
- `ATTENDEE`
- `PAYMENT`
- `EVENT`
- `TICKET`
- `REGISTRATION`
- `REGISTRATION_TICKET`

`REGISTRATION_TICKET` is important because it correctly represents the relationship between registrations and tickets.

---

## SQL Views

### `vw_event_details`

Shows event details with organizer and venue information.

### `vw_registration_details`

Shows registration details with attendee, event, ticket, and payment information.

### `vw_payment_status_report`

Shows payment information and related registration/event/attendee data.

### `vw_confirmed_bookings_per_event`

Shows the number of confirmed bookings for each event.

---

## Features

### CRUD Operations

The app supports full CRUD:

- Create using `INSERT`
- Read using `SELECT`
- Update using `UPDATE`
- Delete using `DELETE`

CRUD pages:

- Organizers
- Venues
- Events
- Attendees
- Payments
- Registrations

### Reports

Reports are built using SQL views:

- Events report
- Registrations report
- Payments report
- Confirmed bookings report

### Upload

CSV upload is supported for:

- Attendees
- Venues

### Export

Reports can be exported as:

- CSV
- Excel-compatible `.xls`
- Browser print/PDF

### Query Lab

The Query Lab lets users run safe read-only SQL queries and view the results as a table.

Default query:

```sql
SELECT * FROM ATTENDEE
ORDER BY AttendeeID ASC
```

---

## Installation on Windows

Open Command Prompt or PowerShell inside the `Web` folder.

### 1. Create a virtual environment

```bat
python -m venv .venv
```

### 2. Activate the virtual environment

Command Prompt:

```bat
.venv\Scripts\activate
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Install dependencies

```bat
python -m pip install -r requirements.txt
```

### 4. Create `.env`

Command Prompt:

```bat
copy .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and add your MySQL password:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=BibliothecaEventDB
FLASK_SECRET_KEY=change-this-secret
```

### 5. Create the database

```bat
mysql -u root -p < sql\final_corrected_with_views.sql
```

### 6. Run the website

```bat
python -m flask --app app run --debug --port 5001
```

Open:

```text
http://127.0.0.1:5001
```

---

## Installation on Linux or WSL

From the `Web` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mysql -u root -p < sql/final_corrected_with_views.sql
python -m flask --app app run --debug --port 5001
```

Open:

```text
http://127.0.0.1:5001
```

---

## Daily Run

After the first setup, do not rerun the full SQL script unless you want to reset the database.

Windows:

```bat
cd Web
.venv\Scripts\activate
python -m flask --app app run --debug --port 5001
```

Linux/WSL:

```bash
cd Web
source .venv/bin/activate
python -m flask --app app run --debug --port 5001
```

---

## Important Database Note

The data is not stored inside the `sql` folder.

The real data is stored inside MySQL in:

```sql
BibliothecaEventDB
```

The SQL files are scripts used to create or update the database structure.

---

## Git Ignore Notes

The `.gitignore` file excludes local or generated files such as:

- `.env`
- `.venv/`
- `__pycache__/`
- `.pytest_cache/`
- editor files
- logs

This keeps the repository clean and avoids uploading local passwords or virtual environment files.

---

## Suggested Demo Flow

1. Open the dashboard.
2. Show the summary cards.
3. Open `Events`.
4. Add a new event using the modal.
5. Edit an existing event.
6. Delete a temporary test event.
7. Open `Attendees`.
8. Show that rows are ordered by primary key.
9. Open `Register`.
10. Create a registration.
11. Open reports.
12. Export a report as CSV or Excel.
13. Open Query Lab and run:

```sql
SELECT * FROM ATTENDEE
ORDER BY AttendeeID ASC;
```

14. Open Upload/Export and show CSV upload/export support.

---

## Final Status

The project includes:

- Complete original phase documentation
- Corrected SQL implementation
- Normalized relational schema
- SQL views for reports
- Connected Flask + MySQL web application
- CRUD operations
- Modal add/edit forms
- CSV upload
- CSV/Excel export
- Query Lab
- Professional dashboard UI
- Screenshots and setup documentation

