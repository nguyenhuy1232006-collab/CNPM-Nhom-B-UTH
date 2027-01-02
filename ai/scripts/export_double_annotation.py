import json
import math
import random
from pathlib import Path

SEED = 42
RATIO = 0.25  # 25% >= 20% yêu cầu

def export_blind_sample(input_path: Path, output_path: Path, fields_to_hide: list[str]):
    with input_path.open("r", encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    if not records:
        print(f"[WARN] Empty file: {input_path}")
        return
    k = max(1, math.ceil(len(records) * RATIO))
    rng = random.Random(SEED)
    sampled = rng.sample(records, k)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        for rec in sampled:
            blind = dict(rec)
            for field in fields_to_hide:
                if field in blind:
                    blind[field] = None
            blind["annotator_label"] = ""
            blind["annotator_note"] = ""
            f.write(json.dumps(blind, ensure_ascii=False) + "\n")
    print(f"[INFO] Exported {k}/{len(records)} blind records -> {output_path}")

if __name__ == "__main__":
    export_blind_sample(
        Path("ai/data/splits/ai01/test.jsonl"),
        Path("ai/data/annotation/double_annotation_ai01_blind.jsonl"),
        fields_to_hide=["label", "is_hard_negative", "is_no_answer"],
    )
    export_blind_sample(
        Path("ai/data/splits/ai02/test.jsonl"),
        Path("ai/data/annotation/double_annotation_ai02_blind.jsonl"),
        fields_to_hide=["label_status"],
    )
