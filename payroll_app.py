"""Secured Payroll App.

A command-line payroll program with a login screen and role-based access.
Admins can add users and run payroll. Users can view the user list only.

Originally built for Strayer University CIS261 (Course Project Phase 4),
then cleaned up for this portfolio: passwords are now stored as salted
PBKDF2 hashes instead of plain text, password entry is hidden, and number
and date inputs are validated.
"""

import getpass
import hashlib
import hmac
import os
import re
import secrets

USER_FILE = "user_data.txt"
EMPLOYEE_FILE = "employee_data.txt"
ROLES = ("Admin", "User")
PBKDF2_ITERATIONS = 200_000
DATE_PATTERN = re.compile(r"^(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/\d{4}$")


class Login:
    """The signed-in user and their role."""

    def __init__(self, user_id, role):
        self.user_id = user_id
        self.role = role


# ---------------------------------------------------------------------------
# Password handling
# ---------------------------------------------------------------------------

def hash_password(password, salt=None):
    """Return (salt_hex, hash_hex) for a password using PBKDF2-SHA256."""
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return salt.hex(), digest.hex()


def verify_password(password, salt_hex, hash_hex):
    """Check a password against a stored salt and hash in constant time."""
    _, candidate = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(candidate, hash_hex)


# ---------------------------------------------------------------------------
# User file: user_id|salt|hash|role
# ---------------------------------------------------------------------------

def load_users(filename=USER_FILE):
    """Load user records from the file into a dict keyed by user ID."""
    users = {}
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                parts = line.strip().split("|")
                if len(parts) != 4:
                    continue
                user_id, salt, pw_hash, role = parts
                users[user_id] = {"salt": salt, "hash": pw_hash, "role": role}
    except FileNotFoundError:
        print("User data file not found. Run seed_demo_data.py first.")
    return users


def save_user(filename, user_id, password, role):
    """Append one user with a hashed password."""
    salt, pw_hash = hash_password(password)
    with open(filename, "a", encoding="utf-8") as file:
        file.write(f"{user_id}|{salt}|{pw_hash}|{role}\n")


def add_users(filename=USER_FILE):
    """Admin only: prompt for new users until the admin types End."""
    users = load_users(filename)
    while True:
        user_id = input("Enter new User ID (or 'End' to finish): ").strip()
        if user_id.lower() == "end":
            break
        if not user_id or "|" in user_id:
            print("User ID cannot be blank or contain '|'.")
            continue
        if user_id in users:
            print("That User ID already exists. Try a different one.")
            continue

        password = getpass.getpass("Enter Password (hidden): ").strip()
        if len(password) < 8:
            print("Password must be at least 8 characters.")
            continue

        role = input("Enter role (Admin/User): ").strip().capitalize()
        if role not in ROLES:
            print("Role must be Admin or User.")
            continue

        save_user(filename, user_id, password, role)
        users[user_id] = {"role": role}
        print(f"User '{user_id}' added as {role}.\n")


def display_users(filename=USER_FILE):
    """Show user IDs and roles. Passwords are never displayed."""
    print("\nUser Records")
    print("-" * 32)
    for user_id, record in load_users(filename).items():
        print(f"User ID: {user_id:<12} Role: {record['role']}")


def login_process(filename=USER_FILE, max_attempts=3):
    """Ask for credentials and return a Login on success, else None."""
    users = load_users(filename)
    for attempt in range(1, max_attempts + 1):
        user_id = input("User ID: ").strip()
        password = getpass.getpass("Password (hidden): ").strip()
        record = users.get(user_id)
        # Same message for a wrong ID or wrong password, so IDs can't be guessed.
        if record and verify_password(password, record["salt"], record["hash"]):
            print(f"Login successful. Welcome, {user_id} ({record['role']}).\n")
            return Login(user_id, record["role"])
        print(f"Invalid User ID or password. Attempts left: {max_attempts - attempt}")
    print("Too many failed attempts. Access denied.")
    return None


# ---------------------------------------------------------------------------
# Payroll
# ---------------------------------------------------------------------------

def is_valid_date(date_str):
    """True for dates written as mm/dd/yyyy."""
    return bool(DATE_PATTERN.match(date_str))


def ask_date(prompt):
    while True:
        value = input(prompt).strip()
        if is_valid_date(value):
            return value
        print("Please use mm/dd/yyyy.")


def ask_number(prompt, minimum=0.0, maximum=None):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Please enter a number.")
            continue
        if value < minimum or (maximum is not None and value > maximum):
            print(f"Please enter a value between {minimum} and {maximum}.")
            continue
        return value


def calculate_pay(hours, rate, tax_rate):
    """Return (gross, tax, net) pay."""
    gross = hours * rate
    tax = gross * tax_rate
    return gross, tax, gross - tax


def write_record(filename, record):
    with open(filename, "a", encoding="utf-8") as file:
        file.write("|".join(str(field) for field in record) + "\n")


def run_payroll_module(filename=EMPLOYEE_FILE):
    """Admin only: enter employee hours, then print a payroll report."""
    while True:
        from_date = ask_date("FROM date (mm/dd/yyyy): ")
        to_date = ask_date("TO date (mm/dd/yyyy): ")
        name = input("Employee name: ").strip().replace("|", " ")
        hours = ask_number("Total hours worked: ", 0, 168)
        rate = ask_number("Hourly rate: ", 0)
        tax_rate = ask_number("Income tax rate (decimal, e.g. 0.2 for 20%): ", 0, 1)
        write_record(filename, [from_date, to_date, name, hours, rate, tax_rate])

        if input("Type 'End' to finish or press Enter to add another: ").strip().lower() == "end":
            break

    generate_report(filename)


def generate_report(filename=EMPLOYEE_FILE, report_date=None):
    """Print each matching employee's pay and the totals."""
    if report_date is None:
        report_date = input("Report FROM date (mm/dd/yyyy or 'All'): ").strip()
    print()
    if report_date.lower() != "all" and not is_valid_date(report_date):
        print("Invalid date format. Please use mm/dd/yyyy.\n")
        return None

    totals = {"employees": 0, "hours": 0.0, "tax": 0.0, "net": 0.0}
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                fields = line.strip().split("|")
                if len(fields) != 6:
                    continue
                from_date, to_date, name, hours, rate, tax_rate = fields
                hours, rate, tax_rate = float(hours), float(rate), float(tax_rate)
                if report_date.lower() != "all" and from_date != report_date:
                    continue

                gross, tax, net = calculate_pay(hours, rate, tax_rate)
                print(f"{name}  ({from_date} - {to_date})")
                print(f"  Hours: {hours:<6} Rate: ${rate:,.2f}  Gross: ${gross:,.2f}")
                print(f"  Tax rate: {tax_rate:.0%}  Income tax: ${tax:,.2f}  Net pay: ${net:,.2f}\n")

                totals["employees"] += 1
                totals["hours"] += hours
                totals["tax"] += tax
                totals["net"] += net
    except FileNotFoundError:
        print("No payroll data found.\n")
        return None

    print("--- Totals ---")
    print(f"Employees: {totals['employees']}")
    print(f"Hours:     {totals['hours']:,.1f}")
    print(f"Income tax: ${totals['tax']:,.2f}")
    print(f"Net pay:    ${totals['net']:,.2f}\n")
    return totals


# ---------------------------------------------------------------------------
# Menus
# ---------------------------------------------------------------------------

def admin_menu():
    while True:
        print("--- Admin Menu ---")
        print("1. Manage Users")
        print("2. Run Payroll")
        print("3. Payroll Report")
        print("4. Logout")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_users()
            display_users()
        elif choice == "2":
            run_payroll_module()
        elif choice == "3":
            generate_report()
        elif choice == "4":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Try again.")


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("=== Secured Payroll App ===")
    user = login_process()
    if not user:
        return
    if user.role == "Admin":
        admin_menu()
    elif user.role == "User":
        print("Access level: User. You can view user records only.")
        display_users()
    else:
        print("Unknown role. Access denied.")


if __name__ == "__main__":
    main()
