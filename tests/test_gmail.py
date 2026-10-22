import base64
import tempfile
import unittest
from pathlib import Path

from registration_collector.gmail import download


class FakeRequest:
    def __init__(self, response):
        self.response = response

    def execute(self, num_retries=0):
        return self.response


class FakeMessages:
    def __init__(self):
        self.list_calls = []
        self.get_calls = []

    def list(self, **kwargs):
        self.list_calls.append(kwargs)
        if "pageToken" in kwargs:
            return FakeRequest({"messages": [{"id": "second"}]})
        return FakeRequest({"messages": [{"id": "first"}], "nextPageToken": "more"})

    def get(self, **kwargs):
        self.get_calls.append(kwargs)
        raw = base64.urlsafe_b64encode(b"From: sender@example.com\nSubject: Account created\n\nWelcome!").decode()
        return FakeRequest({"raw": raw})


class FakeUsers:
    def __init__(self, messages):
        self._messages = messages

    def messages(self):
        return self._messages


class FakeService:
    def __init__(self):
        self.message_resource = FakeMessages()

    def users(self):
        return FakeUsers(self.message_resource)


class DownloadTests(unittest.TestCase):
    def test_pagination_local_files_and_resume(self):
        with tempfile.TemporaryDirectory() as temporary:
            service = FakeService()
            directory = Path(temporary) / "mail"
            self.assertEqual(download(service, directory, query="newer_than:1y"), (2, 0))
            self.assertEqual(download(service, directory, query="newer_than:1y"), (0, 2))
            self.assertEqual(sorted(path.name for path in directory.iterdir()), ["first.eml", "second.eml"])
            self.assertEqual((directory / "first.eml").stat().st_mode & 0o777, 0o600)
            self.assertEqual(len(service.message_resource.get_calls), 2)
            self.assertEqual(service.message_resource.list_calls[0]["q"], "newer_than:1y")
            self.assertTrue(service.message_resource.list_calls[0]["includeSpamTrash"])

    def test_rejects_unsafe_message_id(self):
        class UnsafeMessages(FakeMessages):
            def list(self, **kwargs):
                return FakeRequest({"messages": [{"id": "../outside"}]})

        with tempfile.TemporaryDirectory() as temporary:
            service = FakeService()
            service.message_resource = UnsafeMessages()
            with self.assertRaises(ValueError):
                download(service, Path(temporary) / "mail")


if __name__ == "__main__":
    unittest.main()
