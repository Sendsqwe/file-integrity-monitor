import os
import hashlib
import json
import argparse
from datetime import datetime


def baseline(target: str = "test_target"):
    IGNORE_DIRS = {".git", "__pycache__", ".venv"}
    BASE_DIR = os.path.abspath(target)
    dict_base = dict()
    if not os.path.isdir(BASE_DIR):
        raise FileNotFoundError(f"Directory not found: {BASE_DIR}")
    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for name in files:
            full_path = os.path.join(root, name)
            rel_path = os.path.relpath(full_path, BASE_DIR)
            try:
                with open(full_path, "rb") as f:
                    h = hashlib.sha256()
                    while True:
                        chunk = f.read(65536)
                        if not chunk:
                            break
                        h.update(chunk)
                    dict_base[rel_path] = h.hexdigest()
            except PermissionError:
                print(f"[SKIP] Permission denied: {rel_path}")
                continue
    return dict_base


def check(target, baseline_path, report_path=None):
    dict_report = {
        "added": [],
        "modified": [],
        "deleted": [],
        "ok": [],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "target": os.path.abspath(target),
    }
    try:
        with open(baseline_path, "r", encoding="utf-8") as f:
            old = json.load(f)
    except FileNotFoundError as e:
        print(e)
        return
    current = baseline(target)
    for cfile, chash in current.items():
        if cfile not in old:
            print(f"[ADDED] {cfile}")
            dict_report["added"].append(cfile)
        elif old[cfile] != chash:
            print(f"[MODIFIED] {cfile}")
            dict_report["modified"].append(cfile)
        elif old[cfile] == chash:
            print(f"[OK] {cfile}")
            dict_report["ok"].append(cfile)
    for ofile in old:
        if ofile not in current:
            print(f"[DELETED] {ofile}")
            dict_report["deleted"].append(ofile)
    print(
        f"\nSUMMARY | OK: {len(dict_report['ok'])} | "
        f"MODIFIED: {len(dict_report['modified'])} | "
        f"ADDED: {len(dict_report['added'])} | "
        f"DELETED: {len(dict_report['deleted'])}"
    )
    if report_path:
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(dict_report, f, ensure_ascii=False, indent=4)
        print(f"[+] Report saved: {os.path.abspath(report_path)}")


def init(target, baseline_path):
    init_bl = baseline(target)
    try:
        with open(baseline_path, "w", encoding="utf-8") as f:
            json.dump(init_bl, f, ensure_ascii=False, indent=4)
        print(f"[+] Baseline saved: {baseline_path}")
    except IsADirectoryError as e:
        print(e)
        return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="File Integrity Monitor (FIM)")
    parser.add_argument("mode", choices=["init", "check"], help="Operation mode")
    parser.add_argument("target", help="Target directory to monitor")
    parser.add_argument(
        "-b", "--baseline", default="baseline.json", help="Path to baseline JSON file"
    )
    parser.add_argument(
        "-r", "--report", default=None, help="Optional path to save JSON report"
    )
    args = parser.parse_args()
    try:
        if args.mode == "init":
            init(args.target, args.baseline)
        elif args.mode == "check":
            check(args.target, args.baseline, args.report)
    except FileNotFoundError as e:
        print(e)
