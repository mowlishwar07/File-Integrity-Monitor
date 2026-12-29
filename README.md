# File Integrity Monitoring System

A simple Python File Integrity Monitoring (FIM) tool that detects **modified**, **newly created**, and **deleted** files in any selected directory using **SHA-256** cryptographic hashing.

Includes both a terminal interface and a lightweight Tkinter desktop UI — with **zero external dependencies**.

## Features

- Create a SHA-256 baseline of all files in a folder (recursively)
- Scan for **Modified**, **New**, and **Deleted** files
- Manually update the baseline with explicit confirmation
- Never automatically modifies the baseline during scans
- Handles invalid paths, missing/corrupted JSON, and unreadable files gracefully
- Works on Windows, macOS, and Linux

## Built With

Python 3 standard library only:
- `hashlib` — SHA-256 hashing
- `json` — Baseline storage
- `os` — Directory traversal
- `pathlib` — Cross-platform path handling
- `tkinter` — Simple desktop UI (`gui.py`)

## Project Structure

```text
file-integrity-monitor/
├── main.py         # Terminal menu interface
├── gui.py          # Simple desktop UI
├── fim.py          # Core hashing and comparison logic
├── baseline.json   # Local baseline storage (gitignored)
├── .gitignore
└── README.md
```

## How to Run

### Desktop UI
```bash
python gui.py
```

### Terminal Interface
```bash
python main.py
```

*(On Linux/macOS, use `python3` if needed.)*

## Author

**Mowlishwar T**
