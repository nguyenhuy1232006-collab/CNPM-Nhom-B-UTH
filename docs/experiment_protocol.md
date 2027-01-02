# Experiment Protocol (Cổng G0) — Phân hệ Knowledge (`erp_knowledge_student`)

- **Mã thẻ Jira:** `OD-12` (cập nhật ngoại lệ G0 tại `OD-27`)
- **Phân hệ / Add-on:** Knowledge (`custom_addons/erp_knowledge_student`, Odoo 19.0)
- **Phạm vi AI:** `KNW-AI-01` (`KNW-FR-06` / `KNW-MF-06`) và `KNW-AI-02` (`KNW-FR-07` / `KNW-MF-07`)
- **Ngày khóa thiết kế:** 17/12/2026 (cập nhật G1: 02/01/2027)
- **Người soạn:** Mỹ Tâm
- **Người review / phê duyệt G0:** Leader (Huy Nguyễn) & Giảng viên hướng dẫn
- **Trạng thái:** Đã cập nhật đề xuất ngoại lệ G0 tại `OD-27`, chờ duyệt trước khi train Baseline G2 (Sprint 4)

## 0. Cam kết tuân thủ bắt buộc (LOCAL-01..03 & EXP-01)

1. Toàn bộ quá trình huấn luyện, fine-tune, embedding, rerank, suy luận, kiểm chứng (verifier) và đánh giá cho cả `KNW-AI-01` và `KNW-AI-02` chạy **100% nội bộ** trên máy/Docker/hạ tầng của nhóm.
2. Tuyệt đối **không gọi API bên thứ ba**, không dùng cloud fallback, không dùng remote model judge, không gửi PII/tài liệu khách hàng ra ngoài.
3. Không dùng tập test tự sinh hoàn toàn theo chính rule mà model đang học để tuyên bố đạt nghiệp vụ.
4. Mọi ngưỡng chất lượng, split ID, seed và ngoại lệ G0 dưới đây phải được **khóa và phê duyệt trước khi train**; không tự hạ ngưỡng sau khi xem kết quả test.

---

# PHẦN A — `KNW-AI-01`: Tìm tri thức theo câu hỏi có phiên bản và quyền

## A.1. Câu hỏi nghiệp vụ, Input/Output, đơn vị dự đoán, cutoff & nhãn

- **Câu hỏi nghiệp vụ:** Khi người dùng nội bộ đặt câu hỏi (có thể là tiếng Việt có dấu, không dấu, hoặc hỏi nhiều ý cùng lúc), hệ thống có thể truy xuất đúng Top-$k$ bài/đoạn tri thức **đã công bố, đúng phiên bản hiệu lực và còn quyền truy cập**, đồng thời biết từ chối (`no-answer` / `abstained`) khi không có bằng chứng phù hợp hay không?
- **Đơn vị dự đoán:** Cặp `(query_context, knowledge_chunk)` có gắn `article_id`, `version_id`, `acl_scope`.
- **Thời điểm dự đoán & cutoff (`as-of`):** Tại thời điểm tạo `prediction_request` (`requested_at`). Mọi bài nháp (`draft`), bài lưu trữ (`archived`), phiên bản chưa công bố, hoặc nội dung không có quyền tại `cutoff` đều bị loại bằng **ACL/Status pre-filter trước** bước retrieval/rerank. Ngay **trước khi trả kết quả** (post-retrieval ACL re-check), hệ thống bắt buộc kiểm tra lại quyền truy cập hiện hành; nếu quyền bị thu hồi sau thời điểm `cutoff`, kết quả bị **chặn trả** và đánh dấu trạng thái **`expired`** theo `SYS-02`.
- **Input:**
  - `query_text`: câu hỏi của người dùng (chuẩn hóa whitespace, giữ nguyên bản gốc cho tiếng Việt không dấu/nhiều ý).
  - `candidate_pool`: tập các đoạn (`chunk`) từ bài tri thức đã `published`, thuộc `company_id` và `acl_scope` mà `requester` có quyền đọc tại `cutoff` (lọc cứng trước retrieval).
  - Metadata kèm theo: `taxonomy`, `version_number`, `effective_date`, `locale`.
- **Output:**
  - Top-$k$ (`k=5`) đoạn/bài tri thức xếp hạng kèm: `score` (đã hiệu chuẩn), `explanation_span` (đoạn khớp ý), `source_article_id`, `version_id`, `effective_date`.
  - Trạng thái: `proposed` (đủ tin cậy), `abstained` (không đủ căn cứ / `no-match`), `expired` (quyền bị thu hồi sau `cutoff` theo `SYS-02`), hoặc `failed`.
  - Trường truy vết bắt buộc: `input_snapshot_hash`, `cutoff`, `model_version`, `tokenizer_version`, `schema_version`, `source_version`.
- **Nhãn (Ground Truth):**
  - Nhãn mức độ liên quan `relevance` theo thang bậc: `0` (không liên quan / hard negative), `1` (liên quan một phần), `2` (liên quan trực tiếp, đủ trả lời), cộng thêm cờ `no_answer = true/false` ở mức query.
  - **Quy tắc `no_answer` (đồng bộ `docs/LABELING_GUIDE.md`):** Với câu hỏi nhiều ý, xét khả năng trả lời trên **tổng hợp các đoạn được phép đọc** (không chỉ yêu cầu một đoạn đơn lẻ đạt `relevance = 2`).
  - Nhãn do người dùng nghiệp vụ/nhóm gán nhãn theo `docs/LABELING_GUIDE.md`; không suy nhãn từ output model và không coi "không click" mặc định là không liên quan.
- **Tách bạch kiểm thử bảo mật và đánh giá xếp hạng:** Kiểm thử **ACL/Status pre-filter** (bắt buộc chặn 100% bài `draft`/`archived` và bài ngoài quyền) được thực hiện **tách biệt** với bộ đánh giá **hard negatives** của bộ xếp hạng (ranker).

## A.2. Data Feasibility & Chiến lược chống rò rỉ (`DATA-01..04`)

### Nguồn dữ liệu hợp pháp & ánh xạ sang thực thể ERP

| Nguồn dự kiến | Giấy phép / Quyền sử dụng | Ánh xạ sang thực thể `erp.knowledge.article` | Trạng thái |
| --- | --- | --- | --- |
| Dữ liệu QA/FAQ tiếng Việt công khai (VD: benchmark truy xuất văn bản/QA tiếng Việt có giấy phép CC/MIT/Apache) | Kiểm tra & ghi rõ URL + license trong `dataset_manifest.json` ở G1 | Văn bản gốc → `article.body` / `chunk`; tiêu đề/chủ đề → `taxonomy`; câu hỏi → `query_text` | Đã ghi mẫu & SHA-256 ở `dataset_manifest.json` |
| Bộ tài liệu nội bộ đồ án / tài liệu hướng dẫn ERP đã công bố (tự biên soạn, không PII) | Quyền sở hữu của nhóm UTH, không chứa dữ liệu khách hàng thật | Tạo các bài có nhiều phiên bản (`v1`, `v2`), trạng thái (`draft`, `published`, `archived`) và phân quyền giả lập | Nhóm tự xây & kiểm duyệt |

> **Lưu ý dữ liệu tổng hợp:** Dữ liệu tự sinh (paraphrase tiếng Việt không dấu, biến thể hỏi nhiều ý) chỉ dùng bổ sung cho tập train/stress test, **không dùng toàn bộ tập test tự sinh theo rule** để nghiệm thu.

### Đối chiếu quy mô sàn (`DATA-04` — Ranking / Semantic Search)

| Tiêu chí | Sàn bắt buộc (`DATA-04`) | Kế hoạch của nhóm |
| --- | --- | --- |
| Query/context độc lập | ≥ 500 | ≥ 500 (tối thiểu 100 ở test) |
| Candidate objects | ≥ 2.000 | ≥ 2.000 chunks/bài (có version & taxonomy) |
| Cặp có nhãn | ≥ 5.000 | ≥ 5.000 cặp |
| Hard negatives | ≥ 30% tổng negative | ≥ 30% (chọn câu trùng từ khóa nhưng sai phiên bản, sai điều kiện, sai taxonomy, hoặc bài đã archive) |
| No-match / cold-start | Có bắt buộc | Tối thiểu 10–15% query test là `no-answer` |
| Double-annotation | ≥ 20% mẫu kiểm tra | ≥ 20% tập test (tối thiểu 2 người gán độc lập, báo cáo Cohen's $\kappa$ / Fleiss' $\kappa$, hòa giải bất đồng trước khi khóa test) |

### Chiến lược split chống rò rỉ (`DATA-03`)

- Tỷ lệ mặc định: **70% train / 15% validation / 15% test** (chia **trước** augmentation, oversampling, học vocabulary/normalizer).
- **Group split:** Gom nhóm theo `source_article_id`, `paraphrase_group_id`, `document_hash` và `query_origin`. Mọi biến thể (bản có dấu/không dấu, bản dịch, bản sửa phiên bản của cùng bài nguồn) chỉ nằm trong **một** split.
- Tập test cuối cùng được khóa hash; cấm tune ngưỡng, chọn checkpoint hoặc chỉnh hard negative trên tập test.

### 5 ca khó bắt buộc & tổ hợp ≥ 2 ca khó (`KNW-AI-01-RQ-05`)

1. **Bài bị thu hồi / lưu trữ (`archived`)** nhưng trùng nhiều từ khóa với câu hỏi.
2. **Hai phiên bản mâu thuẫn** (VD: `POLICY-A v1` vs `POLICY-A v2`).
3. **Câu hỏi tiếng Việt không dấu** (có từ dễ nhầm nghĩa khi bỏ dấu).
4. **Câu hỏi nhiều ý** (cần ghép thông tin hoặc báo rõ chỉ trả lời được một phần).
5. **Quyền truy cập vừa đổi** (bài từng public vừa chuyển private/thu hồi group khi job đang chạy → chặn trả & đánh dấu `expired` theo `SYS-02`).
- **Tổ hợp bắt buộc (≥ 2 ca khó cùng xuất hiện):**
  - Combo 1: *Câu hỏi không dấu* + *hai phiên bản mâu thuẫn* → phải trả đúng phiên bản hiện hành, cảnh báo xung đột.
  - Combo 2: *Câu hỏi nhiều ý* + *một phần nguồn bị thu hồi quyền/archive* → chỉ trả phần còn quyền, báo rõ phần thiếu.

## A.3. Model tự học, Baselines, Ablations & Seeds (`EXP-01..03`)

- **Kiến trúc đề xuất (tự fine-tune):** Dual Encoder đa ngữ/tiếng Việt (mã nguồn mở có giấy phép thương mại/học thuật phù hợp, chạy nội bộ):
  - **Backbone chốt cố định:** `intfloat/multilingual-e5-small` (phù hợp RAM 16 GB).
  - **Phần đóng băng:** Token embedding layer + các layer đầu (dùng LoRA rank thấp trên projection layers Q/K/V).
  - **Phần học (fine-tune):** Top transformer layers / LoRA adapters + pooling/projection head (lưu checkpoint/adapter thực sự thay đổi & checksum).
- **Objective / Loss:** Contrastive loss (**MultipleNegativesRankingLoss / InfoNCE**) kết hợp **hard negatives** và **margin/cosine loss** cho nhãn phân bậc (0/1/2), kèm ngưỡng hiệu chuẩn `abstain_threshold` học trên tập validation (Temperature Scaling / Platt Scaling).
- **Random seeds cố định (3 seeds):** `42`, `123`, `2026`.
- **Baselines công bằng (≥ 2, cùng split & candidate pool):**
  1. **Baseline 1 (Rule/Lexical):** `BM25` (trên token đã tách từ tiếng Việt, áp cùng ACL pre-filter).
  2. **Baseline 2 (Model nền đóng băng):** **Frozen dense retrieval** (dùng đúng backbone `intfloat/multilingual-e5-small` nhưng **không fine-tune**).
- **Ablations bắt buộc (≥ 2):**
  1. **Ablation 1:** Bỏ **hard negatives** (chỉ dùng random in-batch negatives) để chứng minh vai trò phân biệt điều kiện/phiên bản gần giống nhau.