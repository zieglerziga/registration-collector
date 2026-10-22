"""Read-only Gmail API download, retaining complete RFC 822 messages."""

import base64
import re
from pathlib import Path

from .storage import write_private


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
MESSAGE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def authorize(credentials_file: Path, token_file: Path):
    """Authorize an installed app; keep the reusable token on local disk."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    if not credentials_file.is_file():
        raise FileNotFoundError(f"OAuth client file not found: {credentials_file}")

    credentials = None
    if token_file.is_file():
        credentials = Credentials.from_authorized_user_file(str(token_file), SCOPES)
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
        credentials = flow.run_local_server(port=0)
    write_private(token_file, credentials.to_json().encode("utf-8"))
    return credentials


def download(service, maildir: Path, query: str | None = None, include_spam_trash: bool = True) -> tuple[int, int]:
    """Save each Gmail message once, named by its stable Gmail message ID."""
    maildir.mkdir(mode=0o700, parents=True, exist_ok=True)
    downloaded = existing = 0
    page_token = None
    while True:
        arguments = {"userId": "me", "maxResults": 500, "includeSpamTrash": include_spam_trash}
        if query:
            arguments["q"] = query
        if page_token:
            arguments["pageToken"] = page_token
        page = service.users().messages().list(**arguments).execute(num_retries=3)
        for item in page.get("messages", []):
            message_id = item["id"]
            if not MESSAGE_ID.fullmatch(message_id):
                raise ValueError(f"Unexpected Gmail message ID: {message_id!r}")
            destination = maildir / f"{message_id}.eml"
            if destination.exists():
                existing += 1
                continue
            response = service.users().messages().get(userId="me", id=message_id, format="raw").execute(num_retries=3)
            raw = response.get("raw")
            if not raw:
                raise ValueError(f"Gmail returned no raw content for message {message_id}")
            message = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
            write_private(destination, message)
            downloaded += 1
        page_token = page.get("nextPageToken")
        if not page_token:
            break
    return downloaded, existing
