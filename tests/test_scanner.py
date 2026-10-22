import json
import tempfile
import unittest
from email.message import EmailMessage
from pathlib import Path

from registration_collector.scanner import registration_record, scan


def mail(subject, body, sender="Accounts <hello@example.com>", html=False):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = "Person <person@gmail.com>"
    message["Subject"] = subject
    message["Date"] = "Thu, 22 Oct 2026 12:00:00 +0000"
    if html:
        message.set_content("Alternative content")
        message.add_alternative(body, subtype="html")
    else:
        message.set_content(body)
    return message.as_bytes()


class ScannerTests(unittest.TestCase):
    def test_english_confirmation(self):
        record = registration_record(mail("Confirm your email address", "Please verify your new account."), "abc.eml")
        self.assertEqual(record["sender"], "hello@example.com")
        self.assertEqual(record["sender_domain"], "example.com")
        self.assertEqual(record["recipient_addresses"], ["person@gmail.com"])
        self.assertEqual(record["gmail_id"], "abc")

    def test_hungarian_accented_subject(self):
        record = registration_record(mail("Sikeres regisztráció", "Üdvözöljük!"), "hu.eml")
        self.assertIsNotNone(record)

    def test_hungarian_formal_confirmation(self):
        record = registration_record(mail("Erősítse meg e-mail címét", "Köszönjük!"), "formal.eml")
        self.assertIsNotNone(record)

    def test_html_only_registration_phrase(self):
        record = registration_record(mail("Hello", "<html><body><p>Thank you for signing up!</p></body></html>", html=True), "html.eml")
        self.assertIsNotNone(record)

    def test_login_and_newsletter_are_excluded(self):
        self.assertIsNone(registration_record(mail("Password reset", "Your account has been created."), "reset.eml"))
        self.assertIsNone(registration_record(mail("Newsletter", "Confirm your email address."), "news.eml"))

    def test_unrelated_mail_is_excluded(self):
        self.assertIsNone(registration_record(mail("Your delivery", "Your parcel is arriving."), "other.eml"))

    def test_first_sender_and_name_stay_together(self):
        raw = mail("Account created", "Welcome.", sender="First <z@example.com>, Second <a@example.net>")
        record = registration_record(raw, "multi.eml")
        self.assertEqual(record["sender"], "z@example.com")
        self.assertEqual(record["sender_name"], "First")
        self.assertEqual(record["sender_domain"], "example.com")

    def test_scan_writes_json_and_unique_senders(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            maildir = root / "mail"
            maildir.mkdir()
            (maildir / "1.eml").write_bytes(mail("Account created", "Welcome."))
            (maildir / "2.eml").write_bytes(mail("Sikeres regisztráció", "Üdvözöljük!"))
            (maildir / "3.eml").write_bytes(mail("Order confirmation", "Thanks for ordering."))
            output = root / "result.json"
            result = scan(maildir, output)
            self.assertEqual(result["senders"], ["hello@example.com"])
            self.assertEqual(len(result["registrations"]), 2)
            self.assertEqual(json.loads(output.read_text()), result)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)


if __name__ == "__main__":
    unittest.main()
