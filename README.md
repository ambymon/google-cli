# gcli — Google services from your terminal

A small, single-purpose CLI for working with Google services straight from the command line (and from AI coding agents like Claude Code). One OAuth2 login covers all of them.

- **Gmail** — list, search, read, send, reply, drafts
- **Google Drive** — files, folders, upload, download
- **Google Sheets** — read, write, create
- **Google Calendar** — events: view, create, edit, delete
- **Google Docs** — read, create, append text
- Two output formats: a human-readable table and `--json` for automation
- One OAuth2 flow for every service

> **You bring your own Google Cloud project and OAuth credentials.** This repo ships no keys or tokens — `credentials.json` and `token.json` are git-ignored and stay on your machine. See [SETUP.md](SETUP.md) for the full step-by-step.

## Quick start

```bash
git clone https://github.com/ambymon/google-cli.git
cd google-cli
pip3 install -r requirements.txt
pip3 install -e .

# Put your OAuth credentials.json next to setup.py (see SETUP.md), then:
gcli auth status   # opens a browser once to authorize
gcli mail list --max 3
```

Full setup, including how to create the Google Cloud project and download `credentials.json`, is in **[SETUP.md](SETUP.md)**.

## Usage

### Gmail

```bash
gcli mail list                              # latest 20 messages
gcli mail list --max 50                      # latest 50
gcli mail search "from:boss subject:report"  # search
gcli mail read <id>                          # read a message
gcli mail send --to "a@b.com" --subject "Subject" --body "Text"
gcli mail reply <id> --body "Reply text"
gcli mail drafts                             # list drafts
gcli mail draft --to "a@b.com" --subject "Subject" --body "Text"
```

### Google Drive

```bash
gcli drive ls                                # files in root
gcli drive ls <folder_id>                    # files in a folder
gcli drive search "file name"
gcli drive upload <local_path>
gcli drive upload <local_path> --folder <folder_id>
gcli drive download <file_id> <local_path>
gcli drive mkdir "New folder"
gcli drive delete <file_id>                  # asks for confirmation
```

### Google Sheets

```bash
gcli sheets list                             # all spreadsheets
gcli sheets read <id>                         # first sheet
gcli sheets read <id> --range "A1:D10"
gcli sheets write <id> --range "A1" --data '[[1,2],[3,4]]'
gcli sheets create "Spreadsheet name"
```

### Google Calendar

```bash
gcli calendar events                         # today's events
gcli calendar events --days 7                # next 7 days
gcli calendar create --title "Meeting" --start "2026-04-01 10:00" --end "2026-04-01 11:00"
gcli calendar edit <event_id> --title "New title"
gcli calendar delete <event_id>              # asks for confirmation
```

### Google Docs

```bash
gcli docs list                               # all documents
gcli docs read <id>                           # document text
gcli docs create "Title" --body "Initial text"
gcli docs append <id> --text "Append text"
```

### JSON output

Add `--json` for structured output — handy when an AI agent or script consumes it:

```bash
gcli --json mail list
gcli --json drive ls
gcli --json calendar events --days 7
```

## Project layout

```
google-cli/
  README.md
  SETUP.md            # step-by-step first-time setup
  setup.py            # package install
  requirements.txt    # dependencies
  credentials.json    # YOUR OAuth credentials (git-ignored, you provide)
  token.json          # OAuth token (git-ignored, created on first login)
  gcli/               # CLI source
    main.py           # entry point
    auth.py           # OAuth2 authorization
    mail.py / drive.py / sheets.py / calendar.py / docs.py
    output.py         # output formatting
```

## Security

- `credentials.json` and `token.json` are **never** committed — both are in `.gitignore`.
- Delete commands always ask for confirmation.
- Tokens are stored locally only and grant access to your Google account — don't share them.

## License

MIT — see [LICENSE](LICENSE).
