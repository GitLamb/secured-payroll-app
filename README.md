# Secured Payroll App

A Python command-line payroll program with a secure login and role-based access. Admins manage users and run payroll; regular users get a read-only view. Built for Strayer University **CIS261 (Course Project Phase 4)** and then hardened for this portfolio.

![Admin login and payroll report](docs/screenshots/admin-payroll-report.png)

## What it does

- **Login with roles.** Every session starts with a User ID and password. Admins see the full menu; Users can only view the user list.
- **User management (Admin).** Add users with a role. Duplicate IDs, short passwords and invalid roles are rejected.
- **Payroll entry (Admin).** Enter pay period dates, hours, hourly rate and tax rate for each employee. Records are saved to a file.
- **Payroll report (Admin).** Gross pay, income tax and net pay per employee, filtered by start date or for all records, with totals.

## Security work

The course version stored and displayed passwords in plain text. This version fixes that:

| Course version | Portfolio version |
| --- | --- |
| Passwords saved as plain text | Salted **PBKDF2-SHA256** hashes (200,000 iterations) |
| Password typed visibly | Hidden entry with `getpass` |
| User list printed every password | Only User IDs and roles are shown |
| "User ID not found" told attackers which IDs exist | One generic error for any bad login |
| Unlimited login attempts | Locked out after 3 failed attempts |
| Crashed on a non-number | Numbers, tax rates and `mm/dd/yyyy` dates are validated |
| Constant-time compare not used | `hmac.compare_digest` for password checks |

The submitted course code is kept in [`original/`](original/) for comparison.

## Screenshots

These are captured from real runs of the app using the fictional demo data. Passwords never appear on screen.

| User role (read-only) | Failed logins |
| --- | --- |
| ![User view](docs/screenshots/user-view.png) | ![Failed login](docs/screenshots/failed-login.png) |

![Admin adds a user](docs/screenshots/add-user.png)

## Run it

Requires Python 3.8 or newer. No extra packages.

```bash
git clone https://github.com/GitLamb/secured-payroll-app.git
cd secured-payroll-app
python seed_demo_data.py   # creates demo users and sample payroll
python payroll_app.py
```

Demo logins (fictional):

| Role | User ID | Password |
| --- | --- | --- |
| Admin | `1001` | `DemoAdmin!1` |
| User | `2001` | `DemoUser!1` |

Run the tests:

```bash
python -m unittest discover -s tests
```

## Tech used

Python 3 · `hashlib` (PBKDF2) · `hmac` · `secrets` · `getpass` · regular expressions · file I/O · `unittest`

## Project structure

```
payroll_app.py        the app: login, roles, user management, payroll, reports
seed_demo_data.py     creates demo users and sample payroll records
tests/                unit tests for hashing, pay math, dates and reports
docs/screenshots/     images used in this README
original/             the code as submitted for CIS261
```

## About

Built by **Jason Lambert**, owner of Kustom Grade Solutions LLC (custom technology, AI automation and project solutions). 
