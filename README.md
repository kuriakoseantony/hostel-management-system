# Hostel Management System

A Django web application for running college hostels, from admitting students and allotting beds to handling complaints, leave and mess bills. Each user gets a dashboard based on their role.

## Roles

| Role | Responsibilities |
|---|---|
| Admin | Manages hostels and user accounts, admits students, views analytics and reports |
| Warden | Allots beds, approves leave, verifies payments |
| Caretaker | Handles complaints, verifies leave requests, tracks meals and inventory |
| Security | Records gate entry and exit, logs night patrols |
| Student | Raises complaints, applies for leave, chooses meals, pays bills |

## How it works

- **Bed allotment** locks the bed row inside a transaction, so the same bed cannot be given to two students.
- **Leave requests** pass through caretaker verification and warden approval before security records the gate exit.
- **Complaints** have a response deadline based on their category and are escalated when it is missed.
- **Mess bills** are reduced for meals a student skips. A warden verifies each payment before the receipt is released.

Payments are simulated; no real payment gateway is connected.

## Built with

Python, Django 5.2, MySQL or SQLite, Tailwind CSS, ReportLab

## Running locally

```bash
git clone https://github.com/kuriakose antony/hostel-management-system.git
cd hostel-management-system
python -m venv hostel_env
source hostel_env/bin/activate      # Windows: hostel_env\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # Windows: copy .env.example .env
```

Set `SECRET_KEY` and your database details in `.env`. Use `DB_ENGINE=sqlite` to skip MySQL, or create a `hostel_management` database first.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

After signing in the first time, set your user's role to **Admin** at `/admin/`.

## Scheduled jobs

Run these with cron or Windows Task Scheduler:

| Command | Purpose |
|---|---|
| `python manage.py check_sla_escalations` | Escalates overdue complaints |
| `python manage.py check_leave_overdue` | Flags students who have not returned from leave |
| `python manage.py generate_monthly_bills` | Creates the previous month's mess bills |
