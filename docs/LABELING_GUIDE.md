# Hướng dẫn gán nhãn dữ liệu (G1 Draft) — Phân hệ Knowledge

| Thông tin | Chi tiết |
| --- | --- |
| Mã thẻ Jira | `OD-12` (liên kết `docs/experiment_protocol.md`) |
| Phạm vi AI | `KNW-AI-01` (Relevance & `no-answer`) và `KNW-AI-02` (Case-to-article, source spans & PII redaction) |
| Người lập | Mỹ Tâm |
| Người review | Leader: Huy Nguyễn · Giảng viên: Nguyễn Văn Chiến |
| Ngày lập | 17/12/2026 |

## Nguyên tắc chung

- Không dùng dữ liệu chứa PII thật của khách hàng; mọi ví dụ PII trong bộ dữ liệu kiểm thử đều là dữ liệu giả hợp lệ.
- Không suy nhãn tự động từ output của model; không coi hành vi "không click" mặc định là không liên quan.
- Tối thiểu 20% tập test phải được gán nhãn độc lập bởi 2 người (double-annotation) và hòa giải bất đồng trước khi khóa test.

## 1. Quy tắc gán nhãn `KNW-AI-01` (Tìm tri thức có phiên bản & quyền)

### 1.1. Thang điểm liên quan (`relevance`)

| Mức điểm | Ý nghĩa | Quy tắc áp dụng |
| --- | --- | --- |
| `2` | Liên quan trực tiếp | Đoạn tri thức thuộc phiên bản hiện hành, trả lời trực tiếp và đủ điều kiện cho câu hỏi. |
| `1` | Liên quan một phần | Chứa thông tin liên quan nhưng thiếu ý (đối với câu hỏi nhiều ý) hoặc chỉ bổ trợ ngữ cảnh. |
| `0` | Không liên quan / Negative | Gồm hard negative (trùng từ khóa nhưng sai điều kiện, sai phiên bản cũ, hoặc bài ở trạng thái `archived`/`draft`) và random negative (khác chủ đề). |

### 1.2. Cờ `no_answer` & thẻ ca khó (`slice_tags`)

- **`no_answer = true`:** Đánh dấu ở mức query khi toàn bộ `candidate_pool` được phép đọc tại `cutoff` không đủ thông tin để trả lời an toàn. **Đối với câu hỏi nhiều ý (`multi_intent`), xét khả năng trả lời trên tổng hợp các đoạn được phép đọc** (không chỉ yêu cầu một đoạn đơn lẻ đạt `relevance = 2`).
- **`slice_tags`:** Gắn nhãn phân loại cho các mẫu khó: `no_diacritics` (không dấu), `multi_intent` (nhiều ý), `version_conflict` (2 phiên bản mâu thuẫn), `archived_or_revoked` (bài bị thu hồi/lưu trữ), `acl_changed` (quyền vừa đổi).

## 2. Quy tắc gán nhãn `KNW-AI-02` (Tạo đề xuất bài tri thức từ hồ sơ đã giải quyết)

### 2.1. Cấu trúc bài đích (`draft_article`)

Biên tập viên viết/duyệt bài đích theo đúng 4 mục:
1. **Vấn đề (`problem`):** Mô tả ngắn gọn triệu chứng/tình huống thực tế.
2. **Điều kiện (`conditions`):** Phạm vi, phiên bản, phân quyền và tiền điều kiện áp dụng.
3. **Cách xử lý (`resolution`):** Chỉ ghi các bước đã được xác nhận thành công; loại bỏ các giải pháp thử thất bại.
4. **Giới hạn (`limitations`):** Ghi rõ nếu chưa xác định root cause, tài liệu hết hiệu lực hoặc các trường hợp không áp dụng.

### 2.2. Trích dẫn (`citations`), ẩn PII (`redaction_report`) & thiếu nguồn

- Mọi khẳng định sự kiện (factual claim) trong bài đích phải trỏ tới `(source_id, version_id, span_start, span_end, quote)` chính xác trong hồ sơ nguồn. **`span_start` / `span_end` tính theo offset ký tự UTF-8 nửa mở `[start, end)` trên văn bản nguồn đã chuẩn hóa NFC.**
- Mọi thông tin nhạy cảm/PII trong case (họ tên khách, email, SĐT, địa chỉ, mã định danh, số tài khoản, mật khẩu/token) phải được ghi vào `redaction_report` và thay bằng placeholder (`[CUSTOMER_NAME]`, `[EMAIL]`, `[PHONE]`, ...), **bao gồm cả nội dung `citations.quote` hiển thị ở bản xem trước giao diện người dùng (UI preview)**.
- **Quy tắc thống nhất `insufficient_source`:**
  - Thiếu bước xác thực, có nhiều khách chung thread chưa tách rõ, hoặc tài liệu nguồn mâu thuẫn/không ổn định/hết hiệu lực → gắn `insufficient_source = true` và **bắt buộc `abstained`**.
  - Trường hợp **chỉ thiếu nguyên nhân gốc rễ (root cause)** nhưng đã xác định được cách giải quyết/workaround có xác nhận → vẫn gắn **`proposed` đính kèm `warnings` + `limitations`**.

## 3. Quy trình Double-Annotation & Hòa giải bất đồng (≥ 20% tập test)

1. Hai người gán nhãn độc lập, không xem kết quả của nhau trước khi hoàn tất.
2. Tính chỉ số đồng thuận (Cohen's $\kappa$ cho nhãn phân bậc/cờ; tỷ lệ khớp span và PII cho `KNW-AI-02`).
3. Các mẫu bất đồng được rà soát cùng người duyệt thứ ba/Leader; ghi nhận lý do chốt nhãn cuối vào `annotation_log.csv` trước khi khóa tập test.
