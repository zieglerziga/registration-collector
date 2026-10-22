"""Command line entry point."""

import argparse
import sys
from pathlib import Path

from .gmail import authorize, download
from .scanner import scan


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Find account-registration messages in Gmail")
    commands = result.add_subparsers(dest="command", required=True)
    for name in ("download", "scan", "sync"):
        command = commands.add_parser(name)
        command.add_argument("--maildir", type=Path, default=Path("data/mail"))
        if name in {"download", "sync"}:
            command.add_argument("--credentials", type=Path, required=True, help="Google OAuth desktop client JSON")
            command.add_argument("--token", type=Path, default=Path.home() / ".config/registration-collector/token.json")
            command.add_argument("--query", help="Optional Gmail search query; default scans all mail")
            command.add_argument("--exclude-spam-trash", action="store_true")
        if name in {"scan", "sync"}:
            command.add_argument("--output", type=Path, default=Path("data/registrations.json"))
    return result


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        if arguments.command in {"download", "sync"}:
            from googleapiclient.discovery import build

            credentials = authorize(arguments.credentials, arguments.token)
            service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
            downloaded, existing = download(
                service, arguments.maildir, arguments.query, not arguments.exclude_spam_trash
            )
            print(f"Downloaded {downloaded} messages; {existing} already on disk.", file=sys.stderr)
        if arguments.command in {"scan", "sync"}:
            result = scan(arguments.maildir, arguments.output)
            for sender in result["senders"]:
                print(sender)
            print(
                f"Found {len(result['registrations'])} registration messages from "
                f"{len(result['senders'])} addresses. Saved {arguments.output}",
                file=sys.stderr,
            )
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
