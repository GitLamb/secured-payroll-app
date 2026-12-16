"""Create demo users and sample payroll records so the app can be tried out.

All names and credentials here are fictional demo data.
Demo logins:  Admin -> 1001 / DemoAdmin!1    User -> 2001 / DemoUser!1
"""

import os

from payroll_app import EMPLOYEE_FILE, USER_FILE, save_user, write_record

DEMO_USERS = [
    ("1001", "DemoAdmin!1", "Admin"),
    ("2001", "DemoUser!1", "User"),
]

DEMO_PAYROLL = [
    ["01/06/2025", "01/12/2025", "Alex Rivera", 40.0, 25.00, 0.12],
    ["01/06/2025", "01/12/2025", "Jordan Lee", 32.5, 22.50, 0.10],
    ["01/06/2025", "01/12/2025", "Sam Patel", 45.0, 31.75, 0.18],
    ["01/13/2025", "01/19/2025", "Alex Rivera", 38.0, 25.00, 0.12],
]


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    for path in (USER_FILE, EMPLOYEE_FILE):
        if os.path.exists(path):
            os.remove(path)
    for user_id, password, role in DEMO_USERS:
        save_user(USER_FILE, user_id, password, role)
    for record in DEMO_PAYROLL:
        write_record(EMPLOYEE_FILE, record)
    print("Demo data created.")
    print("Admin login: 1001 / DemoAdmin!1")
    print("User login:  2001 / DemoUser!1")


if __name__ == "__main__":
    main()
