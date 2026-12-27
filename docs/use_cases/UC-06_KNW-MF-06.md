# UC-06 — Tìm tri thức theo câu hỏi AI có phiên bản & quyền (`KNW-MF-06`)

## 1. Thông tin định danh & Truy vết

| Thuộc tính | Nội dung |
| :--- | :--- |
| **Mã Use Case** | `UC-06` |
| **Tên Use Case** | Tìm tri thức theo câu hỏi AI có phiên bản và quyền (`KNW-AI-01`) |
| **Ánh xạ yêu cầu** | `KNW-MF-06` · `KNW-AI-01` · `KNW-FR-06` · `KNW-AC-06` |
| **Tài liệu đối chiếu** | `Knowledge/REQUIREMENTS.md` (`KNW-MF-06`, `KNW-RQ-CORE-01..05`) · `docs/SRS.md` (§6.6) · `docs/ROLE_MATRIX.md` · `docs/SWD.md` (AI API Contract) · `docs/experiment_protocol.md` |
| **Người phụ trách** | Hoàng Đức Anh Quân — Jira `OD-18` |
| **Actor chính (Primary)** | `Reader` (`group_knowledge_reader`) |
| **Actor phụ (Secondary)** | `Odoo Knowledge System` (`erp_knowledge_student`), `Local AI Service` (`internal_net` — `intfloat/multilingual-e5-small`) |
| **Kích hoạt (Trigger)** | Người đọc nhập câu hỏi ngôn ngữ tự nhiên tại giao diện tìm kiếm AI và gửi yêu cầu tra cứu tri thức nội bộ. |
| **Tiền điều kiện (Preconditions)** | 1. Người dùng đã đăng nhập với nhóm quyền `Reader` (hoặc cao hơn) trong cùng `company_id` hợp lệ.<br>2. Hệ thống đã có các bài tri thức `published` (phiên bản `current`) được lập chỉ mục hợp lệ theo phạm vi quyền.<br>3. `Local AI Service` (`e5-small`) chạy 100% nội bộ (`LOCAL-01`, CPU-only, không gọi API bên thứ ba). |
| **Hậu điều kiện (Postconditions)** | - **Thành công (`proposed`):** Trả về danh sách gợi ý/trích dẫn kèm mã phiên bản bài nguồn (`version_id`), độ tin cậy và `citations.quote` đã ẩn PII; mọi đề xuất đều nằm trong phạm vi ACL hiện hành của người hỏi.<br>- **Từ chối trả lời (`abstained`):** Hệ thống chủ động không kết luận khi điểm tin cậy dưới ngưỡng hoặc thiếu dữ kiện nguồn (`insufficient_source`).<br>- **Lỗi/Ngoại lệ:** Ghi nhận trạng thái (`expired`, `conflict`) hoặc fallback an toàn về tìm kiếm từ khóa `KNW-MF-03`; không rò rỉ nội dung ngoài quyền và ghi `erp.knowledge.audit.log`. |

---

## 2. Sơ đồ Use Case & Swimlanes

- **Sơ đồ Use Case tổng quan:** Xem [`USE_CASE_OVERVIEW.png`](../diagrams/USE_CASE_OVERVIEW.png) (`UC-06`).
- **Sơ đồ Swimlane chi tiết (Draw.io):** [`SWIMLANE_KNW-MF-06.drawio`](../diagrams/SWIMLANE_KNW-MF-06.drawio)
- **Các làn sử dụng (trái → phải):** `Reader` \| `Odoo Knowledge System` \| `Local AI Service`

![Swimlane KNW-MF-06](../diagrams/SWIMLANE_KNW-MF-06.png)

---

## 3. Luồng chính (Main Flow / Basic Flow)

Luồng mô tả trường hợp chuẩn người đọc đặt câu hỏi và nhận được đề xuất tri thức hợp lệ từ mô hình AI cục bộ:

1. **[Reader]** Nhập câu hỏi tra cứu tri thức và gửi yêu cầu tìm kiếm AI.
2. **[Odoo Knowledge System]** Kiểm tra đồng bộ phía máy chủ:
   - Xác minh quyền người dùng (`ACL`, `Record Rules`, `company_id`, `department`).
   - Chốt bản chụp ngữ cảnh thời điểm truy vấn (`snapshot` / `cutoff`) và sinh `idempotency_key` để chống gửi trùng yêu cầu.
3. **[Odoo Knowledge System]** Tạo job tra cứu và đẩy vào hàng đợi xử lý nền (`queue`).
4. **[Odoo Knowledge System]** Worker lấy job từ hàng đợi, **kiểm tra lại quyền (re-check ACL)** của `Reader` và tính hợp lệ của tập bài nguồn tại thời điểm xử lý trước khi gọi AI.
5. **[Odoo Knowledge System]** Gửi payload câu hỏi cùng danh sách `version_id` / `snapshot` hợp lệ sang `Local AI Service` qua mạng nội bộ (`internal_net`).
6. **[Local AI Service]** Chạy mô hình embedding/inference cục bộ (`intfloat/multilingual-e5-small`), tính điểm tương đồng ngữ nghĩa và trích xuất các đoạn nguồn (`citations.quote`) kèm điểm tin cậy.
7. **[Local AI Service]** Trả kết quả xếp hạng, điểm tin cậy và trích dẫn về cho `Odoo Knowledge System`.
8. **[Odoo Knowledge System]** Kiểm tra ngưỡng tin cậy (`threshold`) và hậu kiểm quyền/trạng thái nguồn:
   - Kết quả đạt ngưỡng tin cậy → gắn trạng thái **`proposed`**.
   - Lưu kết quả liên kết với `version_id` và `idempotency_key`, ghi `erp.knowledge.audit.log`.
9. **[Reader]** Xem danh sách đề xuất tri thức (`proposed`) kèm liên kết tới đúng phiên bản bài nguồn và thực hiện đọc hoặc chấp nhận đề xuất.

---

## 4. Luồng thay thế (Alternative Flows)

### A1 — Điểm tin cậy dưới ngưỡng hoặc câu hỏi không đủ căn cứ (`abstained`) *(Rẽ từ Bước 8)*
1. **Điều kiện rẽ nhánh:** Điểm tương đồng/tin cậy từ `Local AI Service` thấp hơn ngưỡng cho phép (`score < threshold`).
2. **Xử lý hệ thống:**
   - **[Odoo Knowledge System]** Gắn trạng thái **`abstained`** (từ chối đưa ra kết luận không chắc chắn), **không** bịa câu trả lời và hiển thị gợi ý người dùng chuyển sang tìm kiếm từ khóa (`KNW-MF-03`) hoặc diễn đạt lại câu hỏi.
3. **Kết quả / Điểm hội tụ:** Kết thúc luồng an toàn, người dùng nhận thông báo rõ lý do không đủ độ tin cậy.

### A2 — Gửi trùng yêu cầu với cùng `idempotency_key` *(Rẽ từ Bước 2)*
1. **Điều kiện rẽ nhánh:** Người dùng bấm gửi liên tiếp hoặc mạng retry với cùng `idempotency_key`.
2. **Xử lý hệ thống:**
   - **[Odoo Knowledge System]** Nhận diện `idempotency_key` đã tồn tại, không tạo job AI mới mà trả về trạng thái/kết quả của job đã có.
3. **Kết quả / Điểm hội tụ:** Chuyển về Bước 8–9 với kết quả nhất quán, tránh quá tải CPU cho `Local AI Service`.

---

## 5. Luồng ngoại lệ & Ca lỗi bắt buộc (Exception Flows)

### E1 — Thiếu dữ kiện nguồn (`insufficient_source`) *(Rẽ từ Bước 2 hoặc Bước 4)*
1. **Tình huống lỗi:** Trong phạm vi quyền của `Reader` không có bài viết `published` nào phù hợp hoặc dữ liệu nguồn bị trống.
2. **Xử lý hệ thống:** Chặn gọi `Local AI Service`, trả về trạng thái `abstained` với lý do thiếu dữ kiện nguồn (`insufficient_source`), gợi ý người dùng thu hẹp từ khóa hoặc liên hệ `Author`/`Editor`.
3. **Trạng thái & Truy vết:** Không sinh đề xuất sai lệch; không rò rỉ thông tin bài `draft`/`private`/công ty khác.

### E2 — Model AI timeout / down / OOM *(Rẽ từ Bước 6–7)*
1. **Tình huống lỗi:** `Local AI Service` không phản hồi (timeout), ngừng hoạt động (service down) hoặc tràn bộ nhớ (OOM) khi suy luận CPU-only.
2. **Xử lý hệ thống:**
   - **[Odoo Knowledge System]** Bắt lỗi, ghi log kỹ thuật và **tự động fallback về `KNW-MF-03`** (tìm kiếm từ khóa/cơ sở dữ liệu thông thường của Odoo trong đúng phạm vi quyền).
3. **Trạng thái & Truy vết:** Hệ thống vẫn phục vụ người dùng liên tục mà không bị treo; thông báo rõ đang dùng chế độ tìm kiếm chuẩn do dịch vụ AI tạm gián đoạn.

### E3 — Thay đổi quyền hoặc bài nguồn trong lúc chờ queue (`expired`) *(Rẽ từ Bước 4 hoặc Bước 8)*
1. **Tình huống lỗi:** Trong thời gian job nằm trong hàng đợi, quản trị viên thu hồi quyền đọc của `Reader`, đổi phạm vi bài viết (`Company → Private`), hoặc bài nguồn bị lưu trữ (`archived`)/cập nhật phiên bản mới.
2. **Xử lý hệ thống:**
   - **[Odoo Knowledge System]** Khi worker re-check ACL hoặc hậu kiểm kết quả, phát hiện lệch `snapshot` / mất quyền → đánh dấu đề xuất là **`expired`**, ẩn toàn bộ nội dung trích dẫn của nguồn không còn quyền.
3. **Trạng thái & Truy vết:** Ghi `erp.knowledge.audit.log`; người dùng được thông báo đề xuất đã hết hạn và cần tạo truy vấn mới.

### E4 — Xung đột chấp nhận đồng thời (`conflict`) *(Rẽ từ Bước 9)*
1. **Tình huống lỗi:** Hai phiên làm việc hoặc hai request đồng thời thực hiện chấp nhận/cập nhật trạng thái trên cùng một đề xuất AI.
2. **Xử lý hệ thống:**
   - **[Odoo Knowledge System]** Cơ chế khóa lạc quan / kiểm tra phiên bản bản ghi trong DB transaction chỉ cho phép thao tác hợp lệ đầu tiên thành công; thao tác đồng thời còn lại bị từ chối và trả thông báo **`conflict`**.
3. **Trạng thái & Truy vết:** Không ghi đè dữ liệu trái quy tắc; giữ nguyên tính toàn vẹn bản ghi đề xuất.

---

## 6. Ràng buộc Dữ liệu, Model & Bảo mật liên quan

- **Models Odoo 19 tham gia:** `erp.knowledge.article`, `erp.knowledge.article.version`, `erp.knowledge.ai.run`, `erp.knowledge.ai.proposal`, `erp.knowledge.audit.log`.
- **Chuyển đổi trạng thái đề xuất AI:** `queued` → `running` → `proposed` | `abstained` | `expired` (hoặc `fallback_mf03` khi AI lỗi; chặn `conflict` khi accept đồng thời).
- **Quy tắc bảo mật & phân quyền bắt buộc:**
  1. **Không dùng `sudo()` để lách quyền:** Mọi bước nhận yêu cầu, chạy worker và trả kết quả đều phải kiểm tra `ACL`, `Record Rules`, `company_id` và `department` của `Reader`.
  2. **Chạy 100% nội bộ (`LOCAL-01`):** `Local AI Service` chỉ giao tiếp qua `internal_net`, không gửi dữ liệu tri thức ra API bên ngoài.
  3. **Chống lộ dữ liệu sau đổi quyền:** Bắt buộc **re-check ACL** tại worker và hậu kiểm trước khi hiển thị (`expired` nếu nguồn/quyền thay đổi).

---

## 7. Tiêu chí chấp nhận & Ma trận Kiểm chứng (`KNW-AC-06`)

**Tiêu chí gốc (`KNW-AC-06`):** Đề xuất AI bám đúng phiên bản bài nguồn đã công bố, tuân thủ chặt chẽ phân quyền hiện hành và có cơ chế an toàn khi mô hình không chắc chắn hoặc gặp sự cố.

| Mã kiểm thử | Tình huống kiểm chứng | Nhánh tương ứng | Kết quả mong đợi |
| :--- | :--- | :---: | :--- |
| `TC-MF06-01` | Reader gửi câu hỏi hợp lệ, có bài `published` đúng quyền | Main Flow | Chạy qua queue → AI trả kết quả đạt ngưỡng → hiển thị `proposed` kèm `version_id` |
| `TC-MF06-02` | Điểm tin cậy dưới ngưỡng | `A1` | Trả trạng thái `abstained`, không bịa câu trả lời |
| `TC-MF06-03` | Gửi trùng request với cùng `idempotency_key` | `A2` | Không tạo job trùng lặp, trả về kết quả job đã tồn tại |
| `TC-MF06-04` | Không có bài nguồn hợp lệ trong phạm vi quyền | `E1` | Không gọi AI, trả `insufficient_source` / `abstained` |
| `TC-MF06-05` | Dịch vụ AI bị timeout / down / OOM | `E2` | Tự động fallback về `KNW-MF-03` đúng quyền, không treo hệ thống |
| `TC-MF06-06` | Thu hồi quyền hoặc lưu trữ bài nguồn khi job đang chờ | `E3` | Đề xuất bị đánh dấu `expired`, không lộ nội dung bài cũ |
| `TC-MF06-07` | Hai request accept đồng thời trên cùng một đề xuất | `E4` | Duy nhất 1 request thành công, request còn lại báo `conflict` |