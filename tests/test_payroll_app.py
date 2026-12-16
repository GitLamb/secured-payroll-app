import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import payroll_app as app  # noqa: E402


class PasswordTests(unittest.TestCase):
    def test_hash_round_trip(self):
        salt, pw_hash = app.hash_password("CorrectHorse1")
        self.assertTrue(app.verify_password("CorrectHorse1", salt, pw_hash))
        self.assertFalse(app.verify_password("wrong-password", salt, pw_hash))

    def test_same_password_gets_different_salt(self):
        self.assertNotEqual(app.hash_password("same")[1], app.hash_password("same")[1])

    def test_user_file_never_holds_plain_password(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "users.txt")
            app.save_user(path, "1001", "SecretPass9", "Admin")
            with open(path, encoding="utf-8") as f:
                self.assertNotIn("SecretPass9", f.read())
            self.assertEqual(app.load_users(path)["1001"]["role"], "Admin")


class PayrollTests(unittest.TestCase):
    def test_calculate_pay(self):
        gross, tax, net = app.calculate_pay(40, 25, 0.1)
        self.assertAlmostEqual(gross, 1000)
        self.assertAlmostEqual(tax, 100)
        self.assertAlmostEqual(net, 900)

    def test_date_validation(self):
        self.assertTrue(app.is_valid_date("01/15/2025"))
        self.assertFalse(app.is_valid_date("1/15/25"))
        self.assertFalse(app.is_valid_date("13/01/2025"))

    def test_report_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "emp.txt")
            app.write_record(path, ["01/06/2025", "01/12/2025", "A", 10, 20, 0.1])
            app.write_record(path, ["01/13/2025", "01/19/2025", "B", 5, 10, 0.0])
            totals = app.generate_report(path, report_date="All")
            self.assertEqual(totals["employees"], 2)
            self.assertAlmostEqual(totals["net"], 180 + 50)
            only_first = app.generate_report(path, report_date="01/06/2025")
            self.assertEqual(only_first["employees"], 1)


if __name__ == "__main__":
    unittest.main()
