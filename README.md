# File Integrity Monitor (FIM)

A lightweight, zero-dependency Python CLI tool for monitoring directory and file integrity using streaming **SHA-256** hashing.

Designed as a practical Blue Team / SecOps utility to detect unauthorized file modifications, newly dropped files (e.g., web shells), and deleted files (e.g., log tampering).

---

## Features

- **Streaming SHA-256 Hashing:** Reads files in 64 KB chunks so large files can be hashed safely without exhausting RAM (also handles empty 0-byte files accurately).
- **Recursive Directory Scanning:** Walks nested subdirectories via `os.walk()` and tracks clean relative paths.
- **Full Change Detection:** Flags `[ADDED]`, `[MODIFIED]`, `[DELETED]`, and `[OK]` files with a concise summary line.
- **Smart Exclusions:** Automatically skips noisy directories (`.git`, `__pycache__`, `.venv`).
- **Structured JSON Reporting:** Optional `-r / --report` export containing timestamp, target path, and categorized incident lists.
- **Graceful Error Handling:** Handles missing directories, missing baselines, and `PermissionError` without crashing.
- **Zero External Dependencies:** Built purely with the Python standard library (`os`, `hashlib`, `json`, `argparse`, `datetime`).

---

## Requirements

- Python **3.10+** (no third-party packages required)

---

## Usage

### 1. Create a Baseline Snapshot (`init`)
Run `init` on a known-clean directory to generate `baseline.json`:

```bash
python3 fim.py init ./target_dir
```

With a custom baseline path:

```bash
python3 fim.py init ./target_dir -b custom_baseline.json
```

### 2. Audit Directory Integrity (`check`)
Compare the current state of the directory against the saved baseline:

```bash
python3 fim.py check ./target_dir
```

Audit and export a JSON incident report:

```bash
python3 fim.py check ./target_dir -b custom_baseline.json -r audit_report.json
```

### Help

```bash
python3 fim.py -h
```

---

## Example Output

### Terminal
```text
[ADDED] shell.php
[MODIFIED] auth.py
[OK] config/settings.json
[OK] logs/access.log
[DELETED] index.html

SUMMARY | OK: 2 | MODIFIED: 1 | ADDED: 1 | DELETED: 1
[+] Report saved: /path/to/audit_report.json
```

### JSON Report (`audit_report.json`)
```json
{
    "added": [
        "shell.php"
    ],
    "modified": [
        "auth.py"
    ],
    "deleted": [
        "index.html"
    ],
    "ok": [
        "config/settings.json",
        "logs/access.log"
    ],
    "timestamp": "2026-12-21 01:45:00",
    "target": "/path/to/target_dir"
}
```

---

## Operational Security Note

In production environments, store `baseline.json` on a separate read-only or centralized host (or forward alerts to a SIEM) so that an attacker with local privileges cannot tamper with the baseline snapshot itself.

---

## License

MIT License — built for educational and defensive security purposes.
