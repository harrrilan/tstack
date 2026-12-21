"""Check a trusted operator specification against local outputs. No inference or writes."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

import evidence
from handoff import unique

LIMIT = 8 * 1024 * 1024


def workbook(data, sheets):
    from openpyxl import load_workbook  # Read only. Never execute formulas or macros.
    if not isinstance(sheets, dict) or not sheets:
        raise ValueError("Missing worksheet checks")
    with ZipFile(BytesIO(data)) as archive:
        if sum(i.file_size for i in archive.infolist()) > 4 * LIMIT or archive.testzip():
            raise ValueError("Invalid or oversized workbook")
    for cached in (False, True):
        book = load_workbook(BytesIO(data), read_only=True, data_only=cached, keep_links=False)
        try:
            if book.sheetnames != list(sheets):
                raise ValueError("Wrong worksheet names or order")
            for name, cells in sheets.items():
                if not isinstance(cells, dict) or not cells:
                    raise ValueError("Missing cell checks")
                sheet = book[name]
                if sheet.sheet_state != "visible":
                    raise ValueError("Hidden sheet")
                for address, expected in cells.items():
                    if not re.fullmatch("[A-Z]{1,3}[1-9][0-9]{0,6}", address):
                        raise ValueError("Invalid cell reference")
                    formula = isinstance(expected, dict)
                    if formula:
                        if set(expected) != {"formula", "value"} or not expected["formula"].startswith("="):
                            raise ValueError("Require formula and cached value")
                        expected = expected["value" if cached else "formula"]
                    cell = sheet[address]
                    if (type(expected) not in (str, int, float) or expected == ""
                            or cell.data_type == "e" or (cell.data_type == "f") != (formula and not cached)
                            or isinstance(cell.value, bool) or cell.value != expected):
                        raise ValueError(f"Mismatch at {name}!{address}")
        finally:
            book.close()


def verify(record, spec, root):
    if evidence.verify(record) != "REVIEWED_DRAFT":
        raise ValueError("Local review incomplete")
    if set(spec) != {"record_digest", "files"} or spec["record_digest"] != evidence.digest(record):
        raise ValueError("Wrong reviewed version")
    files = spec["files"]
    if not isinstance(files, dict) or not files or root.is_symlink() or not root.is_dir():
        raise ValueError("Missing required files or directory")
    hashes = {}
    for name, checks in files.items():
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", name):
            raise ValueError("Use flat filenames only")
        path = root / name
        if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= LIMIT:
            raise ValueError("Missing, linked, empty or oversized file: " + name)
        data = path.read_bytes()
        if name.endswith(".xlsx"):
            workbook(data, checks)
        elif name.endswith((".md", ".txt")):
            if not isinstance(checks, str) or not checks.strip() or data.decode("utf8") != checks:
                raise ValueError("Text differs from required output")
        else:
            raise ValueError("Unsupported file type")
        hashes[name] = hashlib.sha256(data).hexdigest()
    return dict(status="VERIFIED_FILES", assignment_id=record["id"], version=record["version"],
                record_digest=spec["record_digest"], checks_digest=evidence.digest(spec), files=hashes)


def check(record, spec, root, prior=None):
    try:
        receipt = verify(record, spec, root)
        if prior is not None and receipt != prior:
            raise ValueError("Files or requirements changed since verification")
        return receipt
    except Exception as exc:
        return dict(status="BLOCKED", reason=str(exc) or type(exc).__name__)


def read(path):
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("record", "spec", "directory"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    try:
        prior = read(args.receipt) if args.receipt else None
        if args.receipt and not isinstance(prior, dict):
            raise ValueError("Invalid previous receipt")
        result = check(read(args.record), read(args.spec), args.directory, prior)
    except (OSError, ValueError, RecursionError) as exc:
        result = dict(status="BLOCKED", reason=str(exc))
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["status"] == "VERIFIED_FILES" else 1)
