"""Offline English and Hungarian account-registration mail detection."""

import json
import re
import unicodedata
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses
from html.parser import HTMLParser
from pathlib import Path

from .storage import write_private


SUBJECT_EXCLUDE = re.compile(
    r"password reset|reset your password|one.time (code|password)|sign.in code|login code|"
    r"unsubscribe|newsletter|receipt|invoice|order confirmation|"
    r"jelszo visszaallitas|jelszavad visszaallitasa|belepesi kod|hirlevel|szamla|rendeles"
)
REGISTRATION = re.compile(
    r"confirm (your )?(email( address)?|account|registration)|"
    r"verify (your )?(email( address)?|account)|"
    r"activate (your )?account|activation of your account|"
    r"registration (confirmation|successful|complete|is complete)|"
    r"(your )?account (has been |was )?created|"
    r"thank you for (registering|signing up)|"
    r"thanks for (registering|signing up)|"
    r"welcome to .{2,80} (account|community)|"
    r"sikeres regisztracio|regisztraciod sikeres|"
    r"regisztracio(d|ja|jat)? megerositese|"
    r"e-?mail cime(t|nek) megerositese|"
    r"erositsd meg (az )?(e-?mail cimed(et)?|fiokod(at)?|regisztraciod(at)?)|"
    r"erositse meg (az )?(e-?mail cimet|fiokjat|regisztraciojat)|"
    r"aktiv(a|al)d (a |az )?fiokod(at)?|"
    r"aktivalja (a |az )?fiokjat|"
    r"fiokod (sikeresen )?letrejott|"
    r"koszonjuk,? hogy regisztraltal"
)


def normalized(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text).casefold()
    unaccented = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(unaccented.split())


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "head"}:
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "head"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def _body(message) -> str:
    chunks: list[str] = []
    for part in message.walk():
        if part.is_multipart() or part.get_content_disposition() == "attachment":
            continue
        if part.get_content_type() not in {"text/plain", "text/html"}:
            continue
        try:
            content = part.get_content()
        except (LookupError, UnicodeError, ValueError):
            continue
        if part.get_content_type() == "text/html":
            extractor = _TextExtractor()
            extractor.feed(content)
            content = " ".join(extractor.parts)
        chunks.append(content)
    return " ".join(chunks)[:32000]


def _addresses(message, header: str) -> list[str]:
    return sorted({address.lower() for _, address in getaddresses(message.get_all(header, [])) if "@" in address})


def registration_record(raw: bytes, source_file: str) -> dict | None:
    message = BytesParser(policy=policy.default).parsebytes(raw)
    authors = [(name, address.lower()) for name, address in getaddresses(message.get_all("from", [])) if "@" in address]
    if not authors:
        return None
    sender_name, sender = authors[0]
    subject = str(message.get("subject", ""))
    subject_normalized = normalized(subject)
    if SUBJECT_EXCLUDE.search(subject_normalized):
        return None
    body = normalized(_body(message))
    if not (REGISTRATION.search(subject_normalized) or REGISTRATION.search(body)):
        return None
    return {
        "gmail_id": Path(source_file).stem,
        "sender": sender,
        "sender_name": sender_name,
        "sender_domain": sender.rsplit("@", 1)[1],
        "recipient_addresses": sorted(set(_addresses(message, "to") + _addresses(message, "cc"))),
        "subject": subject,
        "date": str(message.get("date", "")),
        "file": source_file,
    }


def scan(maildir: Path, output: Path) -> dict:
    if not maildir.is_dir():
        raise FileNotFoundError(f"Mail directory not found: {maildir}")
    records = []
    for path in sorted(maildir.glob("*.eml")):
        record = registration_record(path.read_bytes(), path.name)
        if record:
            records.append(record)
    senders = sorted({record["sender"] for record in records})
    result = {"senders": senders, "registrations": records}
    write_private(output, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return result
