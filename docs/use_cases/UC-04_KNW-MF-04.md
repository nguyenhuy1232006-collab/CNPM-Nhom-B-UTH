# UC-04 — KNW-MF-04: Cập nhật và đối chiếu phiên bản bài

## 1. Identity & Traceability

| Thuộc tính | Nội dung |
|---|---|
| Use Case ID | UC-04 |
| Mã luồng | KNW-MF-04 |
| Tên | Cập nhật và đối chiếu phiên bản bài |
| Yêu cầu chức năng | KNW-FR-04 |
| Hợp đồng nghiệp vụ | KNW-RQ-CORE-04 |
| Tiêu chí chấp nhận | KNW-AC-04 |
| Tác nhân chính | Author, Editor / Approver |
| Hệ thống | Odoo Knowledge System |
| Người thực hiện tài liệu | Phan Tấn Phát |

**Mục tiêu:** Cho phép người có quyền tạo phiên bản sửa đổi, đối chiếu nội dung, lưu lịch sử và khôi phục nội dung từ phiên bản cũ mà không ghi đè lịch sử.

**Tiền điều kiện:**
- Bài tri thức đã tồn tại.
- Người thực hiện có quyền chỉnh sửa trong phạm vi được cấp.
- Phiên bản hiện hành của bài được xác định.

**Kích hoạt:** Nội dung kiến thức hoặc quy trình nghiệp vụ thay đổi.

**Hậu điều kiện thành công:**
- Phiên bản sửa đổi được lưu thành revision riêng.
- Lịch sử phiên bản cũ được bảo toàn.
- Chỉ phiên bản được chấp thuận mới trở thành phiên bản hiện hành khi quy trình duyệt được yêu cầu.
- Có thông tin người sửa, thời điểm và lý do thay đổi.

## 2. Use Case & Swimlanes

**Swimlane:** `Author` | `Editor / Approver` | `Odoo Knowledge System`

Sơ đồ: `docs/diagrams/SWIMLANE_KNW-MF-04.drawio`

## 3. Main Flow

| Bước | Author | Editor / Approver | Odoo Knowledge System |
|---|---|---|---|
| 1 | Mở bài tri thức cần cập nhật. | | Kiểm tra quyền truy cập và quyền chỉnh sửa. |
| 2 | | | Xác định và hiển thị phiên bản hiện hành. |
| 3 | Chọn tạo bản sửa từ phiên bản hiện hành. | | Tạo revision nháp mới, giữ nguyên phiên bản hiện hành. |
| 4 | Chỉnh sửa nội dung và nhập lý do thay đổi. | | Lưu nội dung vào revision mới, không ghi đè snapshot cũ. |
| 5 | Yêu cầu đối chiếu phiên bản. | | So sánh bản sửa với phiên bản hiện hành; hiển thị nội dung thêm, sửa và xóa. |
| 6 | Kiểm tra kết quả đối chiếu. | | Không thay đổi trạng thái hoặc nội dung chỉ vì thao tác đối chiếu. |
| 7 | Gửi bản sửa qua quy trình duyệt nếu cần chia sẻ Department hoặc Company. | | Tạo yêu cầu duyệt và lưu snapshot cùng hash của nội dung được gửi. |
| 8 | | Mở snapshot được giao để rà soát. | Kiểm tra quyền reviewer và tính toàn vẹn snapshot. |
| 9 | | Phê duyệt hoặc từ chối bản sửa. | Kiểm tra người duyệt không phải người gửi; kiểm tra version/hash trước khi chấp nhận. |
| 10 | | | Nếu được duyệt, chuyển phiên bản mới thành `current`, phiên bản trước thành `historical`; cập nhật liên kết phiên bản thay thế và thời điểm công bố. |
| 11 | | | Lưu lịch sử phiên bản, người thực hiện, thời điểm và lý do thay đổi. |

## 4. Alternative Flows

### A1 — Bản sửa chỉ dùng trong phạm vi riêng tư

- **Bắt đầu tại bước:** 7.
- Author giữ bài trong phạm vi `private`.
- Hệ thống áp dụng quyền truy cập riêng tư theo chủ sở hữu và chính sách máy chủ.
- Không tự động đưa bài vào hàng đợi duyệt công bố Department hoặc Company.
- Phiên bản hiện hành chỉ được cập nhật theo quyền và quy tắc nghiệp vụ tương ứng.

### A2 — Đối chiếu hai phiên bản lịch sử

- **Bắt đầu tại bước:** 5.
- Người có quyền chọn hai phiên bản cần so sánh.
- Hệ thống kiểm tra quyền xem lịch sử của cả hai phiên bản.
- Hiển thị phần thêm, sửa và xóa.
- Không thay đổi nội dung hoặc trạng thái phiên bản.

### A3 — Khôi phục từ phiên bản cũ

- **Bắt đầu tại bước:** 3.
- Author hoặc người có quyền chọn phiên bản lịch sử làm nguồn khôi phục.
- Hệ thống tạo revision mới với nội dung lấy từ snapshot cũ.
- Snapshot lịch sử gốc vẫn được giữ nguyên.
- Revision mới phải đi qua quy trình duyệt tương ứng trước khi trở thành phiên bản hiện hành.
- Việc khôi phục không hồi sinh quyền truy cập đã bị thu hồi.

## 5. Exception Flows

### E1 — Version conflict do chỉnh sửa đồng thời

- **Bắt đầu tại bước:** 4, 7 hoặc 9.
- Một người khác đã cập nhật bài sau khi Author tạo bản sửa hoặc sau khi snapshot được gửi duyệt.
- Hệ thống so sánh `lock_version` và/hoặc `submitted_version_hash` với trạng thái hiện tại.
- Nếu không còn khớp, hệ thống từ chối thao tác phê duyệt hoặc cập nhật.
- Hiển thị thông báo `version conflict`, yêu cầu người dùng tải lại và đối chiếu thay đổi.
- Không ghi đè phiên bản hiện hành hoặc snapshot đã gửi duyệt.

### E2 — Editor / Approver tự duyệt bản sửa của mình

- **Bắt đầu tại bước:** 9.
- Người duyệt trùng với người gửi yêu cầu.
- Hệ thống từ chối quyết định duyệt.
- Không chuyển phiên bản sang `approved` hoặc `current`.

### E3 — Người duyệt không có quyền

- **Bắt đầu tại bước:** 8 hoặc 9.
- Người mở yêu cầu không phải reviewer được phân công hoặc không có quyền tương ứng.
- Hệ thống từ chối truy cập snapshot hoặc thao tác quyết định.

### E4 — Bản sửa bị từ chối

- **Bắt đầu tại bước:** 9.
- Editor / Approver từ chối bản sửa và nhập lý do.
- Hệ thống chuyển phiên bản sang `rejected`, lưu người duyệt, thời điểm và lý do.
- Phiên bản đang công bố tiếp tục được phục vụ cho người đọc có quyền.
- Snapshot bị từ chối vẫn được lưu trong lịch sử.

### E5 — Snapshot không còn toàn vẹn

- **Bắt đầu tại bước:** 8 hoặc 9.
- Hash của snapshot không khớp với nội dung được gửi duyệt.
- Hệ thống từ chối tiếp tục duyệt hoặc công bố.
- Ghi nhận lỗi để truy vết; không công bố nội dung không đúng snapshot đã duyệt.

## 6. Data / Model / Security Constraints

| Thành phần | Quy tắc |
|---|---|
| `erp.knowledge.article` | Trạng thái bài: `draft`, `published`, `archived`; có `current_version_id` và `lock_version`. |
| `erp.knowledge.article.version` | Trạng thái: `draft`, `pending_review`, `approved`, `current`, `historical`, `rejected`. |
| Phiên bản | `(article_id, version_no)` duy nhất; snapshot đã gửi duyệt là bất biến. |
| Snapshot | Lưu `snapshot_hash`; kiểm tra hash trước khi duyệt/công bố. |
| Version conflict | Kiểm tra `lock_version` và `submitted_version_hash`; dùng transaction và khóa bản ghi hoặc optimistic concurrency control. |
| Review request | Lưu người gửi, người duyệt, snapshot, hash, trạng thái, lý do và thời điểm quyết định. |
| Quyền duyệt | Người gửi không được tự duyệt, kể cả khi đồng thời có vai trò Manager. |
| Công bố | Phiên bản pending không thay thế phiên bản hiện hành. |
| Lịch sử | Phiên bản cũ chuyển thành `historical`, không bị ghi đè hoặc xóa. |
| Khôi phục | Tạo revision mới; không sửa snapshot cũ và không khôi phục quyền đã thu hồi. |
| Audit | Các thao tác submit, approve, reject, restore cần có bằng chứng truy vết phù hợp. |

## 7. Acceptance & Test Verification

| Test ID | Kịch bản | Kết quả mong đợi |
|---|---|---|
| TC-MF04-01 | Tạo bản sửa từ phiên bản hiện hành. | Tạo revision mới, phiên bản hiện hành không đổi. |
| TC-MF04-02 | Chỉnh sửa và nhập lý do. | Lưu revision riêng cùng thông tin thay đổi. |
| TC-MF04-03 | Đối chiếu hai phiên bản. | Hiển thị phần thêm, sửa, xóa; không thay đổi dữ liệu. |
| TC-MF04-04 | Bản sửa đang chờ duyệt. | Bản hiện hành cũ tiếp tục được phục vụ. |
| TC-MF04-05 | Duyệt snapshot hợp lệ. | Phiên bản mới thành `current`, bản cũ thành `historical`. |
| TC-MF04-06 | Nội dung thay đổi sau khi gửi duyệt. | Báo `version conflict`; không công bố snapshot không còn khớp. |
| TC-MF04-07 | Hai người sửa đồng thời. | Phát hiện xung đột; không ghi đè âm thầm. |
| TC-MF04-08 | Người gửi tự duyệt. | Hệ thống từ chối. |
| TC-MF04-09 | Khôi phục phiên bản cũ. | Tạo revision mới, giữ nguyên phiên bản gốc. |
| TC-MF04-10 | Từ chối bản sửa. | Lưu trạng thái `rejected` và lý do; bản hiện hành cũ vẫn phục vụ. |
| TC-MF04-11 | Hash snapshot không khớp. | Không cho duyệt hoặc công bố. |
| TC-MF04-12 | Người không có quyền xem lịch sử. | Không truy cập được phiên bản lịch sử. |

**Kết quả đạt:** Không có thao tác cập nhật, đối chiếu, duyệt hoặc khôi phục nào được phép ghi đè snapshot lịch sử; version conflict phải được kiểm tra ở phía máy chủ.
