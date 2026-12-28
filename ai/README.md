# Gate G1 Dataset Pipeline (`OD-19`)

Thư mục này chứa manifest dữ liệu, các file mẫu JSONL và script kiểm tra/chia tập cho Gate G1 của hai bài toán:
- **`KNW-AI-01`:** Semantic Knowledge Retrieval with Version & ACL
- **`KNW-AI-02`:** Grounded Knowledge Article Proposal from Resolved Case (`KNW-MF-07`)

## Cấu trúc thư mục
```text
ai/
├── README.md
├── requirements.txt
├── data/
│   ├── dataset_manifest.json
│   └── samples/
│       ├── sample_ai01.jsonl
│       └── sample_ai02.jsonl
└── scripts/
    ├── validate_dataset.py
    └── split_dataset.py
```

## Cách chạy kiểm tra (Python 3.10+, không cần cài thêm thư viện)

### 1. Validate schema, UTF-8 NFC (không BOM) và quét PII
```bash
python3 ai/scripts/validate_dataset.py --task KNW-AI-01 --input ai/data/samples/sample_ai01.jsonl
python3 ai/scripts/validate_dataset.py --task KNW-AI-02 --input ai/data/samples/sample_ai02.jsonl
```

### 2. Chia tập `train / val / test` theo `group_id` (chống data leakage, `fixed_seed = 42`)
```bash
python3 ai/scripts/split_dataset.py --task KNW-AI-01 --input ai/data/samples/sample_ai01.jsonl --output-dir ai/data/splits/ai01
python3 ai/scripts/split_dataset.py --task KNW-AI-02 --input ai/data/samples/sample_ai02.jsonl --output-dir ai/data/splits/ai02
```
