# UC-01 — KNW-MF-01: Soạn bài tri thức có cấu trúc

## 1. Identity & Traceability

| Thuộc tính | Nội dung |
|---|---|
| Use Case ID | UC-01 |
| Mã luồng | KNW-MF-01 |
| Tên | Soạn bài tri thức có cấu trúc |
| Yêu cầu chức năng | KNW-FR-01 |
| Hợp đồng nghiệp vụ | KNW-RQ-CORE-01 |
| Tiêu chí chấp nhận | KNW-AC-01 |
| Tác nhân chính | Author |
| Hệ thống | Odoo Knowledge System |
| Người thực hiện tài liệu | Phan Tấn Phát |

**Mục tiêu:** Cho phép Author tạo và lưu bài tri thức dạng bản nháp có cấu trúc, thông tin người chịu trách nhiệm, chủ đề, phạm vi truy cập và nguồn tham khảo.

**Tiền điều kiện:**
- Author đã đăng nhập.
- Author có quyền đóng góp trong phạm vi công ty và chủ đề tương ứng.
- Chủ đề được chọn đang hoạt động.

**Kích hoạt:** Author cần ghi nhận kiến thức mới.

**Hậu điều kiện thành công:**
- Bài tri thức được tạo ở trạng thái `draft`.
- Bài có tiêu đề, chủ đề, tác giả, người chịu trách nhiệm, công ty và phạm vi truy cập.
- Nội dung Markdown được lưu và xử lý an toàn khi hiển thị.
- Nguồn tham khảo đã khai báo được liên kết với bài hoặc phiên bản tương ứng.

## 2. Use Case & Swimlanes

**Swimlane:** `Author` | `Odoo Knowledge System`

Sơ đồ: `docs/diagrams/SWIMLANE_KNW-MF-01.drawio`

## 3. Main Flow

| Bước | Author | Odoo Knowledge System |
|---|---|---|
| 1 | Mở chức năng tạo bài tri thức và chọn chủ đề. | Kiểm tra quyền đóng góp, trạng thái chủ đề và phạm vi công ty. |
| 2 | Nhập tiêu đề và nội dung có cấu trúc: tiêu đề mục, danh sách, bảng, ví dụ và liên kết. | Kiểm tra dữ liệu đầu vào và hỗ trợ các thành phần nội dung được phép. |
| 3 | Chọn bài cha nếu cần tổ chức bài theo cây. | Kiểm tra quan hệ cha-con, công ty và phạm vi truy cập; từ chối nếu tạo vòng lặp. |
| 4 | Đính kèm tệp hoặc khai báo nguồn tham khảo nếu có. | Tạo liên kết nguồn; kiểm tra quyền truy cập nguồn độc lập với quyền truy cập bài. |
| 5 | Chọn phạm vi truy cập và người chịu trách nhiệm. | Kiểm tra phạm vi `private`, `department` hoặc `company`; mặc định người chịu trách nhiệm là Author. |
| 6 | Xem trước bài và kiểm tra liên kết. | Chuyển Markdown thành HTML ở máy chủ và sanitize theo allowlist trước khi hiển thị. |
| 7 | Lưu bài nháp. | Lưu bài với trạng thái `draft`, thông tin tác giả, người chịu trách nhiệm, chủ đề, phạm vi và phiên bản nháp. |
| 8 | Xem thông báo lưu thành công. | Ghi nhận kết quả; đánh dấu cần bổ sung nguồn nếu bài chưa đáp ứng điều kiện nguồn bắt buộc. |

## 4. Alternative Flows

### A1 — Chưa có nguồn tham khảo

- **Bắt đầu tại bước:** 4.
- Author chưa có nguồn tham khảo để đính kèm.
- Hệ thống cho phép tiếp tục lưu bản nháp nếu các thông tin bắt buộc khác hợp lệ.
- Nếu bài thuộc trường hợp bắt buộc có nguồn, hệ thống đánh dấu trạng thái cảnh báo cần bổ sung nguồn.
- Bài vẫn ở trạng thái `draft`; không tự động công bố.

### A2 — Không chọn bài cha

- **Bắt đầu tại bước:** 3.
- Author không chọn bài cha.
- Hệ thống lưu bài ở cấp gốc của cây bài.
- Tiếp tục bước 4.

### A3 — Người chịu trách nhiệm khác Author

- **Bắt đầu tại bước:** 5.
- Author chọn người chịu trách nhiệm khác.
- Hệ thống kiểm tra quyền phân công và phạm vi dữ liệu.
- Chỉ lưu lựa chọn nếu hợp lệ; nếu không, yêu cầu Author chọn người có quyền phù hợp.

## 5. Exception Flows

### E1 — Phát hiện vòng lặp trong cây chủ đề hoặc cây bài

- **Bắt đầu tại bước:** 3.
- Author chọn chính bản ghi hiện tại hoặc một hậu duệ làm bản ghi cha.
- Hệ thống kiểm tra quan hệ cây ở phía máy chủ.
- Hệ thống từ chối thay đổi và hiển thị lỗi rõ ràng.
- Không lưu quan hệ cha-con không hợp lệ.

### E2 — Không đủ quyền đóng góp

- **Bắt đầu tại bước:** 1 hoặc 5.
- Hệ thống xác định Author không có quyền với chủ đề, công ty hoặc phạm vi được chọn.
- Hệ thống từ chối thao tác và thông báo quyền không phù hợp.
- Không tạo hoặc không cập nhật dữ liệu trái quyền.

### E3 — Nguồn tham khảo không được phép truy cập

- **Bắt đầu tại bước:** 4.
- Author khai báo một nguồn mà tài khoản không có quyền truy cập.
- Hệ thống từ chối mở hoặc sử dụng nguồn đó.
- Liên kết nguồn không được xem là quyền truy cập nguồn.

### E4 — Nội dung không an toàn

- **Bắt đầu tại bước:** 2 hoặc 6.
- Nội dung chứa script, iframe, object, embed, form, event-handler, URL `javascript:` hoặc ảnh từ xa không được phép.
- Hệ thống loại bỏ hoặc từ chối thành phần không an toàn theo chính sách sanitize.
- Nội dung xem trước và nội dung lưu trữ phải áp dụng cùng quy tắc xử lý ở máy chủ.

## 6. Data / Model / Security Constraints

| Thành phần | Quy tắc |
|---|---|
| `erp.knowledge.topic` | Có cây chủ đề; `parent_id` không được tạo vòng lặp; mã chủ đề duy nhất trong công ty. |
| `erp.knowledge.article` | Trạng thái `draft`, `published`, `archived`; bài mới bắt đầu ở `draft`. |
| `erp.knowledge.article` | Có `name`, `topic_id`, `owner_id`, `author_id`, `scope`, `company_id`. |
| `erp.knowledge.article.version` | Lưu snapshot nội dung; trạng thái phiên bản độc lập với trạng thái bài. |
| `erp.knowledge.reference` | Nguồn có thể gắn với bài hoặc phiên bản; không tự cấp quyền truy cập nguồn. |
| Phạm vi | `private`, `department`, `company`; kiểm tra quyền ở máy chủ. |
| Cây bài | Không được tự làm cha hoặc chọn hậu duệ làm cha; kiểm tra khi thay đổi `parent_id`. |
| Nội dung | Lưu Markdown gốc; HTML được tạo và sanitize ở máy chủ bằng allowlist. |
| Bảo mật | Người chỉ có quyền đọc bài công bố không được truy cập bản nháp qua tìm kiếm hoặc URL trực tiếp. |
| Tệp riêng tư | Không tự động chuyển thành công khai khi được đính kèm vào bài. |

## 7. Acceptance & Test Verification

| Test ID | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-MF01-01 | Author tạo bài với dữ liệu hợp lệ. | Bài được lưu ở trạng thái `draft`. |
| TC-MF01-02 | Lưu bài chưa có nguồn tham khảo. | Cho phép lưu nếu hợp lệ; đánh dấu cần bổ sung nếu nguồn bắt buộc. |
| TC-MF01-03 | Chọn hậu duệ làm bài cha. | Hệ thống từ chối do vòng lặp. |
| TC-MF01-04 | Chọn chủ đề ngoài phạm vi quyền. | Hệ thống từ chối. |
| TC-MF01-05 | Người chỉ có quyền đọc bài công bố truy cập bản nháp. | Không được truy cập qua giao diện, tìm kiếm hoặc URL. |
| TC-MF01-06 | Nội dung có script hoặc URL nguy hiểm. | Nội dung không thể thực thi hoặc tải tài nguyên nguy hiểm. |
| TC-MF01-07 | Đính kèm tệp riêng tư. | Tệp vẫn giữ nguyên quyền riêng tư. |
| TC-MF01-08 | Thay đổi người chịu trách nhiệm trái quyền. | Hệ thống từ chối. |

**Kết quả đạt:** Tất cả kiểm tra quyền, cây dữ liệu, lưu nháp và sanitize phải được thực hiện ở phía máy chủ; giao diện không phải cơ chế bảo mật duy nhất.
