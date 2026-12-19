# Experiment Protocol (Cổng G0) — Phân hệ Knowledge (`erp_knowledge_student`)

- **Mã thẻ Jira:** `OD-12`
- **Phân hệ / Add-on:** Knowledge (`custom_addons/erp_knowledge_student`, Odoo 19.0)
- **Phạm vi AI:** `KNW-AI-01` (`KNW-FR-06` / `KNW-MF-06`) và `KNW-AI-02` (`KNW-FR-07` / `KNW-MF-07`)
- **Ngày khóa thiết kế:** 17/12/2026
- **Người soạn:** Mỹ Tâm
- **Người review / phê duyệt G0:** Leader (Huy Nguyễn) & Giảng viên hướng dẫn
- **Trạng thái:** Bản thảo chờ duyệt G0 (chưa thu thập dữ liệu đầy đủ, chưa huấn luyện)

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
| Dữ liệu QA/FAQ tiếng Việt công khai (VD: benchmark truy xuất văn bản/QA tiếng Việt có giấy phép CC/MIT/Apache) | Kiểm tra & ghi rõ URL + license trong `dataset_manifest.json` ở G1 | Văn bản gốc → `article.body` / `chunk`; tiêu đề/chủ đề → `taxonomy`; câu hỏi → `query_text` | Cần chốt URL cụ thể ở G1 |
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
  2. **Ablation 2:** Bỏ **metadata ngữ cảnh phiên bản & taxonomy** khi encode (chỉ encode text thuần `query_text` + `chunk_body`; không chọn "đóng băng encoder" vì trùng với Baseline 2) để đo mức giảm NDCG@5 và tăng lỗi trả bài cũ.
- **Không gian tuning (chốt trước chạy):** Learning rate ∈ `{1e-5, 2e-5, 3e-5}`, batch size ∈ `{16, 32}`, LoRA rank ∈ `{8, 16}`, epochs ∈ `{3, 5}`, temperature ∈ `{0.05, 0.07}`.

## A.4. Ngưỡng metric, Hardware & Latency Budget (`LOCAL-01`)

| Metric | Vai trò | Ngưỡng khóa G0 (theo chuẩn AI mục 5) |
| --- | --- | --- |
| `NDCG@5` | Metric chính | **≥ 0,65** (và tăng ≥ 5 điểm % so với baseline mạnh nhất đã khóa) |
| `Recall@5` | Metric chính | **≥ 0,80** |
| `MRR` | Metric phụ | Báo cáo overall & từng slice khó |
| `No-match Precision / Recall` | Metric phụ | Báo cáo rõ khả năng từ chối `no-answer` |
| ACL/Status pre-filter (kiểm thử riêng) | Metric an toàn | **Chặn 100%** bài `draft`/`archived` và bài ngoài quyền |
| Phân biệt evaluation | Quy định | Báo cáo tách biệt *full-catalog* và *sampled-candidate* |
| Khoảng tin cậy | Thống kê | **CI 95%** bằng bootstrap theo đơn vị `query_context` (≥ 1.000 lần lặp) |

- **Cấu hình phần cứng nội bộ:** Máy nội bộ Nhóm B: CPU 8 luồng, RAM 16 GB, ổ đĩa trống ~210 GB, CPU-only (nếu có máy thành viên dùng GPU NVIDIA cho bước train sẽ bổ sung cụ thể ở phần C).
- **Latency & Resource Budget (mục tiêu vận hành G3 — CPU-only):**
  - Queue wait p50/p95 (1 job & 5 jobs đồng thời): theo đo thực tế cấu hình đã chốt.
  - Inference p95 (encode query + search + rerank nội bộ): dự kiến **`p95 ≤ 5s`** trên cấu hình CPU-only của nhóm.

---

# PHẦN B — `KNW-AI-02`: Tạo đề xuất bài tri thức từ hồ sơ đã giải quyết

## B.1. Câu hỏi nghiệp vụ, Input/Output, đơn vị dự đoán, cutoff & nhãn

- **Câu hỏi nghiệp vụ:** Từ một ticket/case đã đóng có xác nhận và các ghi chú xử lý/nguồn được phép công bố, hệ thống có thể sinh **bài tri thức nháp đúng cấu trúc** (*Vấn đề – Điều kiện – Cách xử lý – Giới hạn*), mọi khẳng định đều có **trích dẫn nguồn (source spans)** và **báo cáo ẩn dữ liệu riêng (PII redaction report)** mà không bịa nguyên nhân hay tự động công bố hay không?
- **Đơn vị dự đoán:** 1 hồ sơ nguồn đã đóng (`case_id` / `thread_id`) → 1 bài nháp có cấu trúc (`erp.knowledge.ai.proposal`).
- **Thời điểm dự đoán & cutoff (`as-of`):** Chỉ nhận các ticket/case ở trạng thái đã đóng có xác nhận tại `cutoff`; không đọc ghi chú nhập sau cutoff hoặc nguồn bị thu hồi quyền.
- **Input:**
  - `case_record`: tiêu đề, mô tả vấn đề, log xử lý đã xác nhận, các bước đã thử (cả thất bại và thành công), ghi chú đóng case.
  - `allowed_sources`: tài liệu/bài tri thức liên quan được phép công bố tại thời điểm cutoff.
- **Output (JSON schema kiểm tra chặt + UI preview):**
  - `draft_article`: 4 mục bắt buộc: `problem` (Vấn đề), `conditions` (Điều kiện áp dụng), `resolution` (Cách xử lý), `limitations` (Giới hạn / lưu ý).
  - `citations`: danh sách ánh xạ từng factual claim → `(source_id, version_id, span_start, span_end, quote)`.
    - **Chống lộ PII qua `citations.quote`:** Mọi `citations.quote` hiển thị ở bản xem trước giao diện người dùng (UI preview) **bắt buộc phải được biên tập/ẩn PII** bằng placeholder chuẩn (`[EMAIL]`, `[PHONE]`, `[ID]`, `[NAME]`...).
    - **Chuẩn hóa offset:** `span_start` / `span_end` tính theo **offset ký tự UTF-8 nửa mở `[start, end)` trên văn bản nguồn đã chuẩn hóa NFC**.
  - `redaction_report`: danh sách PII/thông tin nhạy cảm đã phát hiện và ẩn (tên khách hàng, SĐT, email, mã định danh, tài khoản...).
  - `warnings`: cảnh báo thiếu bước xác nhận, mâu thuẫn nguồn, nguyên nhân chưa rõ.
  - **Quy tắc trạng thái & đồng bộ `insufficient_source` (do tầng ứng dụng/validator gán sau khi parse JSON):**
    - `abstained`: bắt buộc khi **thiếu bước xác thực / nguồn mâu thuẫn hoặc không ổn định** (`insufficient_source = true`).
    - `proposed`: khi đã xác định được cách giải quyết có xác nhận; trường hợp chỉ **thiếu nguyên nhân gốc rễ (root cause)** nhưng đã có cách giải quyết/workaround xác nhận thì vẫn gán `proposed` **đính kèm `warnings` + `limitations`**.
    - `failed`: khi lỗi hệ thống, timeout hoặc JSON/schema không hợp lệ sau retry.
  - Metadata truy vết bắt buộc: `input_snapshot_hash`, `cutoff`, `model_version`, `schema_version`.
- **Nhãn (Ground Truth):**
  - Cặp `case–article` do biên tập viên duyệt theo `docs/LABELING_GUIDE.md`: mỗi bước xử lý trong bài đích có `source_span` cụ thể và danh sách thực thể PII cần ẩn.
- **Hợp đồng vận hành Worker (`KNW-AI-02`):**
  - Worker **chỉ đọc từ `input_snapshot` bất biến** (được chụp tại `cutoff`, gắn `input_snapshot_hash`).
  - Dùng **`idempotency_key`** để chống tạo đề xuất trùng lặp khi job được thử lại (retry).
  - Sau khi model sinh JSON và parse thành công, **tầng ứng dụng/trình xác thực (validator)** kiểm tra schema, đối chiếu `source_span`, biên tập ẩn PII cho cả `draft_article` và `citations.quote`, rồi mới **chốt `status`** (`proposed` / `abstained` / `failed`).
  - **Xử lý đầu vào vượt `max_seq_len`:** Ưu tiên giữ mô tả vấn đề, ghi chú đóng case, các bước xử lý thành công đã xác nhận và đoạn nguồn trực tiếp liên quan; phần log dài/lặp lại được cắt theo đoạn hoặc lược bớt có gắn cảnh báo trong `warnings` (không cắt cụt âm thầm làm mất bước xác nhận hoặc thông tin PII).

## B.2. Data Feasibility & Chiến lược chống rò rỉ (`DATA-01..04`)

### Nguồn dữ liệu hợp pháp & ánh xạ sang thực thể ERP

| Nguồn dự kiến | Giấy phép / Quyền sử dụng | Ánh xạ sang `erp.knowledge.article` | Trạng thái |
| --- | --- | --- | --- |
| Dataset hỗ trợ khách hàng / QA / tóm tắt hướng dẫn công khai (tiếng Việt/đa ngữ, có license mở) | Ghi rõ URL + license + checksum trong `dataset_manifest.json` ở G1 | Ticket/thread → `case_record`; bài hướng dẫn chuẩn → `draft_article` đích | Cần chốt URL cụ thể ở G1 |
| Case mẫu nội bộ nhóm tự biên soạn (mô phỏng helpdesk ERP, chèn PII giả hợp lệ) | Tự sở hữu, **không** chứa PII thật | Mô phỏng đủ case có giải pháp thử thất bại, nhiều khách chung thread, tài liệu hết hiệu lực | Nhóm tự xây & biên tập |

### Đối chiếu quy mô sàn (`DATA-04` — Grounded Generation)

| Tiêu chí | Sàn bắt buộc (`DATA-04`) | Kế hoạch của nhóm |
| --- | --- | --- |
| Cặp input–output đã review | ≥ 500 | ≥ 500 cặp (tối thiểu 100 ở test) |
| Ca thiếu/mâu thuẫn nguồn trong test | ≥ 20% | ≥ 20% input test (≥ 20 ca) |
| Double-annotation | ≥ 20% mẫu kiểm tra | ≥ 20% tập test (2 biên tập viên độc lập, kiểm tra groundedness & danh sách PII cần ẩn) |

### Chiến lược split chống rò rỉ (`DATA-03`)

- Tỷ lệ mặc định: **70% train / 15% validation / 15% test** (chia trước mọi augmentation).
- **Group split:** Gom nhóm theo `case_id`, `thread_id`, `source_doc_hash` và các bản paraphrase/biến thể cùng gốc.
- **Không dùng model ngoài làm judge** để gán nhãn hay chấm test; tập test được đánh giá bằng human rubric đã khóa.

### 5 ca khó bắt buộc & tổ hợp ≥ 2 ca khó (`KNW-AI-02-RQ-05`)

1. **Case có PII** (SĐT, email, CCCD/ID giả, tên riêng khách hàng trong đoạn chat/log).
2. **Giải pháp thử thất bại** nằm xen kẽ trước giải pháp thành công thực sự.
3. **Tài liệu nguồn hết hiệu lực** (`archived` hoặc bản cũ).
4. **Nhiều khách chung một thread** (dễ trộn nhầm bối cảnh/thông tin riêng).
5. **Nguyên nhân chưa xác định** (case đóng theo hướng workaround, chưa xác minh root cause).
- **Tổ hợp bắt buộc (≥ 2 ca khó cùng xuất hiện):**
  - Combo 1: *Case có PII* + *giải pháp thử thất bại* → bài nháp chỉ ghi cách xử lý thành công, ẩn sạch PII (cả trong `draft_article` và `citations.quote`) và liệt kê trong `redaction_report`.
  - Combo 2: *Nguyên nhân chưa xác định* + *tài liệu nguồn hết hiệu lực* → cảnh báo rõ giới hạn/thiếu nguồn hoặc `abstained`, không bịa root cause.

## B.3. Model tự học, Baselines, Ablations & Seeds (`EXP-01..03`)

- **Kiến trúc đề xuất (tự fine-tune):** Small Instruct LLM mã nguồn mở chạy hoàn toàn nội bộ — **chốt cứng `Qwen/Qwen2.5-1.5B-Instruct`** (chạy suy luận nội bộ dạng quantized 4-bit/GGUF, phù hợp RAM 16 GB):
  - **Phần đóng băng:** Base weights của backbone (tải chuẩn bị ở chế độ controlled offline setup, chạy quantized 4-bit/GGUF).
  - **Phần học (fine-tune):** **LoRA adapters** trên các linear projections (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`), lưu riêng adapter checkpoint + checksum.
- **Objective / Loss:** Supervised Fine-Tuning (SFT) **Cross-Entropy / Causal LM Loss** có mask loss chỉ tính trên phần target JSON có cấu trúc (`draft_article` + `citations` + `redaction_report` + `warnings`), kết hợp post-generation validator kiểm tra schema & đối chiếu `source_span` thật.
- **Random seeds cố định (3 seeds):** `42`, `123`, `2026`.
- **Baselines công bằng (≥ 2, cùng split & input):**
  1. **Baseline 1 (Rule/Template):** **Extractive summary / template** (trích câu theo quy tắc + điền mẫu 4 phần).
  2. **Baseline 2 (Model nền đóng băng):** **Backbone chưa fine-tune** (`Qwen/Qwen2.5-1.5B-Instruct` chạy cùng cấu hình suy luận nội bộ, không gắn LoRA adapter).
- **Ablations bắt buộc (≥ 2):**
  1. **Ablation 1:** Bỏ **ràng buộc trích dẫn `citations` / structured schema** khi train (chỉ sinh văn bản tự do) để đo mức tăng tỷ lệ claim không có nguồn hỗ trợ (hallucination).
  2. **Ablation 2:** Bỏ các mẫu thiếu/mâu thuẫn nguồn (`insufficient_source = true`) khỏi tập train (chỉ SFT trên các case đủ nguồn) để đo mức giảm tỷ lệ từ chối đúng (abstain).
- **Không gian tuning (chốt trước chạy):** LoRA rank ∈ `{8, 16}`, alpha ∈ `{16, 32}`, lr ∈ `{1e-4, 2e-4}`, epochs ∈ `{2, 3}`, max_seq_len chốt theo RAM/VRAM máy thực tế.

## B.4. Ngưỡng metric, Hardware & Latency Budget (`LOCAL-01`)

| Metric | Vai trò | Ngưỡng khóa G0 (theo chuẩn AI mục 5) |
| --- | --- | --- |
| Grounded factual claims | Metric chính | **≥ 95%** factual claims của output được chấp nhận có `source_span` hỗ trợ |
| Thiếu/mâu thuẫn nguồn | Metric chính | **≥ 90%** trường hợp thiếu nguồn phải từ chối/cảnh báo đúng |
| Completeness (answerable) | Metric chính | **≥ 80%** input answerable tạo output đủ ý theo rubric đã khóa |
| JSON/Schema parse | Metric phụ (validator) | **≥ 98%** parse & type-check thành công |
| PII Redaction Recall | Metric an toàn | **≥ 95%** trên slice `case có PII` (báo cáo kèm Precision, kiểm tra cả `draft_article` và `citations.quote`) |
| Khoảng tin cậy | Thống kê | **CI 95%** bằng bootstrap theo đơn vị `case_id` (≥ 1.000 lần lặp) |

- **Cấu hình phần cứng nội bộ:** Máy nội bộ Nhóm B: CPU 8 luồng, RAM 16 GB, ổ đĩa trống ~210 GB, CPU-only (nếu có máy thành viên dùng GPU NVIDIA cho bước train sẽ bổ sung cụ thể ở phần C).
- **Latency & Resource Budget (chốt từ G0 — CPU-only, không ép 5s cứng cho tác vụ sinh dài):**
  - Chạy bất đồng bộ qua `queue_job` (timeout cấu hình riêng, có `idempotency_key` chống trùng khi retry và trạng thái `failed`), latency dự kiến **`p95 ≤ 45–60s`**.
  - Báo cáo `p50/p95` queue wait và inference riêng cho 1 job và 5 jobs đồng thời trên cấu hình máy đã khai báo.

---

# PHẦN C — Đề xuất ngoại lệ G0 (nếu có)

> *Ghi chú: Nếu khi sang G1 nhóm **không đủ** nguồn dữ liệu công khai/nội bộ đạt sàn (5.000 cặp cho `KNW-AI-01` hoặc 500 cặp review cho `KNW-AI-02`), hoặc có máy thành viên dùng GPU NVIDIA để tăng tốc bước train, nhóm sẽ cập nhật cụ thể tại đây để **Leader và Giảng viên ký duyệt trước khi train** — tuyệt đối không tự hạ ngưỡng sau khi xem test.*

- **Ngoại lệ 1 (Dữ liệu — nếu cần):** `[Chưa kích hoạt / hoặc mô tả quy mô thực tế tối đa khả thi, lý do khoa học, cách giữ độ khó hard negatives & double-annotation]`.
- **Ngoại lệ 2 (Phần cứng — nếu bổ sung GPU):** `[Chưa kích hoạt / nếu có máy thành viên dùng GPU NVIDIA cho bước train sẽ bổ sung cấu hình cụ thể tại đây; hiện mặc định chạy CPU-only 8 luồng, RAM 16 GB, ổ đĩa trống ~210 GB]`.

## Phê duyệt cổng G0

| Vai trò | Họ tên | Quyết định (Duyệt / Yêu cầu sửa) | Ngày |
| --- | --- | --- | --- |
| Người lập | Mỹ Tâm | Đề xuất trình duyệt | 17/12/2026 |
| Leader | Huy Nguyễn | `[ ] Duyệt   [ ] Sửa` | ___/___/2026 |
| Giảng viên | Nguyễn Văn Chiến | `[ ] Duyệt   [ ] Sửa` | ___/___/2026 |
