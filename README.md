# Registration Collector tool
I think you also encountered the problem that you no longer remembered how many services have you registered with your email address. This tool is here to help you to collect and visualize your registration history.
Tool is tested on MacOS. Windows and Linux are not supported yet.
## Requirements:
Your email inbox downloaded as a mbox file from google takeout.

# Usage
Download the latest release from [Releases](https://github.com/zieglerziga/registration-collector/releases) page. Extract the zip file and run the executable file.

## Development environment
This tool uses [uv](https://docs.astral.sh/uv/) and [PyInstaller](https://pyinstaller.org/) to build the executable file.

Python **3.12** with **tkinter** is required. Check tkinter with:

```bash
uv run python -c "import tkinter"
```

### Install dependencies

```bash
uv sync --all-groups
```

### Run the app

```bash
uv run registration-collector
# or
uv run python -m registration_collector
```

### Local mbox during development

Put your Takeout export in [`data/`](data/) (gitignored), for example `data/inbox.mbox`, while you implement loading and parsing.

### Build the executable

```bash
chmod +x scripts/build_macos.sh
./scripts/build_macos.sh
```

Output: `dist/registration-collector`

## License
See the [LICENSE.md](./LICENSE.md) file for details.
