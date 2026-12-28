#!/usr/bin/env python3
"""Group-based train/val/test splitter for Gate G1 JSONL datasets (anti data-leakage)."""

import argparse
import json
import random
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path


def split_by_group(
    input_path: Path,
    output_dir: Path,
    manifest_path: Path,
    task_id: str,
    seed: int | None = None,
) -> int:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if task_id not in manifest["tasks"]:
        print(f"[ERROR] Unknown task_id: {task_id}")
        return 1

    ratios = manifest["tasks"][task_id]["split_ratio"]
    used_seed = seed if seed is not None else manifest.get("fixed_seed", 42)

    groups: dict[str, list[dict]] = defaultdict(list)
    with input_path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                print(f"[ERROR] {input_path}:{line_no}: invalid JSON ({exc}).")
                return 1
            if "group_id" not in record or record["group_id"] in (None, ""):
                print(f"[ERROR] {input_path}:{line_no}: missing group_id.")
                return 1
            gid = unicodedata.normalize("NFC", str(record["group_id"]))
            groups[gid].append(record)

    if not groups:
        print(f"[ERROR] {input_path}: no valid records found.")
        return 1

    group_ids = sorted(groups.keys())
    rng = random.Random(used_seed)
    rng.shuffle(group_ids)

    n = len(group_ids)
    if n < 3:
        train_gids = group_ids[: max(1, n - 2)]
        val_gids = group_ids[len(train_gids) : len(train_gids) + 1]
        test_gids = group_ids[len(train_gids) + 1 :]
    else:
        n_train = max(1, int(round(n * ratios["train"])))
        n_val = max(1, int(round(n * ratios["val"])))
        if n_train + n_val >= n:
            n_train = max(1, n - 2)
            n_val = 1
        train_gids = group_ids[:n_train]
        val_gids = group_ids[n_train : n_train + n_val]
        test_gids = group_ids[n_train + n_val :]

    # Verify strict leak-free separation across splits
    train_set, val_set, test_set = set(train_gids), set(val_gids), set(test_gids)
    if (train_set & val_set) or (train_set & test_set) or (val_set & test_set):
        print("[ERROR] Data leakage detected: overlapping group_id across splits.")
        return 1

    splits = {"train": train_gids, "val": val_gids, "test": test_gids}
    output_dir.mkdir(parents=True, exist_ok=True)

    for split_name, gids in splits.items():
        out_file = output_dir / f"{split_name}.jsonl"
        count = 0
        with out_file.open("w", encoding="utf-8", newline="\n") as out:
            for gid in gids:
                for rec in groups[gid]:
                    line = unicodedata.normalize(
                        "NFC", json.dumps(rec, ensure_ascii=False)
                    )
                    out.write(line + "\n")
                    count += 1
        print(f"[INFO] Wrote {count} records ({len(gids)} groups) -> {out_file}")

    print("Leakage check: 0 overlapping groups (PASS)")
    print(
        f"[INFO] Split complete for {task_id} (seed={used_seed}, total_groups={n}, leak_free=True)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Split JSONL dataset by group_id.")
    parser.add_argument("--manifest", default="ai/data/dataset_manifest.json")
    parser.add_argument("--task", required=True, choices=["KNW-AI-01", "KNW-AI-02"])
    parser.add_argument("--input", required=True, help="Path to input JSONL file")
    parser.add_argument(
        "--output-dir", required=True, help="Directory for train/val/test JSONL"
    )
    parser.add_argument(
        "--seed", type=int, default=None, help="Override fixed_seed from manifest"
    )
    args = parser.parse_args()
    return split_by_group(
        Path(args.input),
        Path(args.output_dir),
        Path(args.manifest),
        args.task,
        args.seed,
    )


if __name__ == "__main__":
    sys.exit(main())
