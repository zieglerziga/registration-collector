# Registration Collector

Download a Gmail mailbox as local `.eml` files, then find English and Hungarian account-registration messages. The scan writes a JSON file with matching messages and prints each unique sender email address. Sender domains can help identify services where you registered; review the matching subjects before treating the list as complete.

The Gmail connection uses the **read-only** API scope. Mail, OAuth tokens, and reports stay on your computer. No message is deleted or modified in Gmail.

## Setup

Python 3.10 or later is required.

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project, enable the **Gmail API**, configure the OAuth consent screen, and create an **OAuth client ID** of type **Desktop app**. Download its client JSON file. If the app is in testing mode, add your Gmail address as a test user.
2. Install the CLI:

   ```sh
   python3 -m venv .venv
   . .venv/bin/activate
   python -m pip install -e .
   ```

3. Download and scan your mailbox:

   ```sh
   registration-collector sync --credentials /path/to/client_secret.json
   ```

The first run opens a browser for Google consent. Its OAuth token is stored at `~/.config/registration-collector/token.json`. Subsequent runs reuse the token. The downloaded messages go to `data/mail/`, and the report goes to `data/registrations.json`. Both are ignored by Git. Keep the client JSON and token private.

For a smaller trial, use Gmail search syntax, for example:

```sh
registration-collector sync --credentials /path/to/client_secret.json --query 'newer_than:1y'
```

By default the downloader includes Spam and Trash to cover the complete mailbox. Use `--exclude-spam-trash` to omit them. An interrupted download can be run again: existing `.eml` files are skipped.

## Work offline

After downloading, scan the saved mail without contacting Google:

```sh
registration-collector scan
registration-collector scan --maildir /path/to/mail --output /path/to/registrations.json
```

`scan` prints one unique **sender address** per line to standard output. Progress and the report path go to standard error, so `registration-collector scan > senders.txt` works. The JSON contains a `senders` list and a `registrations` list with the sender, sender domain, recipient addresses, subject, date, and local filename for each matching message. It does not copy message bodies into the report.

Matching uses explicit English and Hungarian registration, account creation, confirmation, and activation phrases in decoded subjects and message bodies. It excludes obvious password reset, login code, newsletter, receipt, and order messages. Detection is heuristic: a service's unusual wording may be missed, and an unrelated email may match. The sender domain may also belong to a mail provider rather than the service itself.

## Commands

| Command | Action |
| --- | --- |
| `registration-collector download --credentials CLIENT_JSON` | Download Gmail messages to `data/mail/`. |
| `registration-collector scan` | Read saved `.eml` files and write the JSON report. |
| `registration-collector sync --credentials CLIENT_JSON` | Download, scan, and print addresses. |

Use `--maildir` to change the archive directory, `--output` to change the report path, and `--token` to change the OAuth token path. `--query` accepts Gmail search syntax for `download` and `sync`.

## Tests

```sh
make test
```

See [LICENSE.md](LICENSE.md) for the repository's existing license terms.
