#!/usr/bin/env python3
"""Validate Gate G1 JSONL datasets against dataset_manifest.json (UTF-8 NFC, schema, labels, spans, PII)."""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(?:\+84|0)(?:\d[\s.-]?){8,10}(?!\d)")
VALID_AI01_LABELS = {0, 1, 2}


def check_nfc(text: str) -> bool:
    return text == unicodedata.normalize("NFC", text)


def validate_file(data_path: Path, manifest_path: Path, task_id: str) -> int:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if task_id not in manifest["tasks"]:
        print(f"[ERROR] Unknown task_id: {task_id}")
        return 1

    required_fields = set(manifest["tasks"][task_id]["required_fields"])
    errors = 0
    total = 0

    raw_bytes = data_path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        print(f"[ERROR] {data_path}: file contains UTF-8 BOM.")
        errors += 1

    with data_path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            if not check_nfc(line):
                print(f"[ERROR] {data_path}:{line_no}: line is not UTF-8 NFC normalized.")
                errors += 1

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[ERROR] {data_path}:{line_no}: invalid JSON ({exc}).")
                errors += 1
                continue

            missing = required_fields - set(record.keys())
            if missing:
                print(f"[ERROR] {data_path}:{line_no}: missing fields {sorted(missing)}.")
                errors += 1

            if task_id == "KNW-AI-01":
                label = record.get("label")
                if isinstance(label, bool) or label not in VALID_AI01_LABELS:
                    print(
                        f"[ERROR] {data_path}:{line_no}: invalid label {label!r} "
                        f"(expected one of {sorted(VALID_AI01_LABELS)})."
                    )
                    errors += 1

            if task_id == "KNW-AI-02":
                source_text = record.get("source_text_redacted", "")
                if not isinstance(source_text, str):
                    print(f"[ERROR] {data_path}:{line_no}: source_text_redacted must be a string.")
                    errors += 1
                    source_text = ""

                text_to_scan = source_text
                citations = record.get("citations", [])
                if not isinstance(citations, list):
                    print(f"[ERROR] {data_path}:{line_no}: citations must be a list.")
                    errors += 1
                    citations = []

                for cit_idx, cit in enumerate(citations):
                    if not isinstance(cit, dict):
                        print(f"[ERROR] {data_path}:{line_no}: citations[{cit_idx}] must be an object.")
                        errors += 1
                        continue
                    quote = cit.get("quote", "")
                    span = cit.get("span")
                    text_to_scan += " " + (quote if isinstance(quote, str) else "")

                    if (
                        not isinstance(span, list)
                        or len(span) != 2
                        or any(isinstance(x, bool) or not isinstance(x, int) for x in span)
                    ):
                        print(
                            f"[ERROR] {data_path}:{line_no}: citations[{cit_idx}].span "
                            f"must be [start, end] ints, got {span!r}."
                        )
                        errors += 1
                    else:
                        start, end = span
                        if not (0 <= start < end <= len(source_text)):
                            print(
                                f"[ERROR] {data_path}:{line_no}: citations[{cit_idx}].span "
                                f"{span} out of bounds for length {len(source_text)}."
                            )
                            errors += 1
                        elif source_text[start:end] != quote:
                            print(
                                f"[ERROR] {data_path}:{line_no}: citations[{cit_idx}] span mismatch.\n"
                                f"  expected quote: {quote!r}\n"
                                f"  actual slice  : {source_text[start:end]!r}"
                            )
                            errors += 1

                # Scan PII across all fields in draft_4_sections
                draft = record.get("draft_4_sections", {})
                if isinstance(draft, dict):
                    for sec_key, sec_val in draft.items():
                        if isinstance(sec_val, str):
                            text_to_scan += " " + sec_val
                        elif isinstance(sec_val, list):
                            text_to_scan += " " + " ".join(str(x) for x in sec_val)
                elif draft is not None:
                    print(f"[ERROR] {data_path}:{line_no}: draft_4_sections must be an object.")
                    errors += 1

                if EMAIL_RE.search(text_to_scan) or PHONE_RE.search(text_to_scan):
                    print(f"[ERROR] {data_path}:{line_no}: potential unredacted PII detected.")
                    errors += 1

    print(f"[INFO] Checked {total} records in {data_path} for {task_id} -> {errors} error(s).")
    return 0 if errors == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate G1 JSONL dataset files.")
    parser.add_argument("--manifest", default="ai/data/dataset_manifest.json")
    parser.add_argument("--task", required=True, choices=["KNW-AI-01", "KNW-AI-02"])
    parser.add_argument("--input", required=True, help="Path to JSONL file")
    args = parser.parse_args()
    return validate_file(Path(args.input), Path(args.manifest), args.task)


if __name__ == "__main__":
    sys.exit(main())
