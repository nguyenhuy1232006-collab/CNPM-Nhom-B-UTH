# UC-01 — Soạn bài tri thức có cấu trúc (`KNW-MF-01`)

## 1. Thông tin định danh & Truy vết

| Thuộc tính | Nội dung |
| :--- | :--- |
| **Mã Use Case** | `UC-01` |
| **Tên Use Case** | Soạn bài tri thức có cấu trúc |
| **Ánh xạ yêu cầu** | `KNW-MF-01` · `KNW-FR-01` · `KNW-RQ-CORE-01` · `KNW-AC-01` |
| **Người phụ trách** | Phan Tấn Phát (`@phatpt518980-del`) |
| **Actor chính (Primary)** | `Author` |
| **Actor phụ (Secondary)** | `Odoo Knowledge System` |
| **Kích hoạt (Trigger)** | Author có nhu cầu ghi nhận kiến thức mới thành bài tri thức nội bộ. |
| **Tiền điều kiện (Preconditions)** | 1. Người dùng đã đăng nhập bằng tài khoản thuộc công ty tương ứng. <br> 2. Người dùng có quyền đóng góp bài tri thức trong phạm vi được cấp. <br> 3. Chủ đề được chọn tồn tại và đáp ứng điều kiện sử dụng. |
| **Hậu điều kiện (Postconditions)** | - **Thành công:** Bài tri thức được lưu ở trạng thái `draft`, gắn với tác giả, người chịu trách nhiệm, chủ đề, công ty, phạm vi truy cập và thông tin nguồn đã khai báo. <br> - **Thất bại / Từ chối:** Không tạo hoặc không cập nhật dữ liệu trái quyền; dữ liệu hợp lệ trước đó được giữ nguyên; không làm lộ nội dung hoặc metadata ngoài phạm vi được phép. |

## 2. Sơ đồ Use Case & Swimlanes

- **Use Case tổng quan:** [USE_CASE_OVERVIEW.png](../diagrams/USE_CASE_OVERVIEW.png)
- **Swimlane MF-01:** [SWIMLANE_KNW-MF-01.drawio](../diagrams/SWIMLANE_KNW-MF-01.drawio)
- **Các lane:** `Author` · `Odoo Knowledge System`

![Swimlane KNW-MF-01](../diagrams/SWIMLANE_KNW-MF-01.png)

## 3. Luồng chính (Main Flow / Basic Flow)

| Bước | Tác nhân | Mô tả |
| :---: | :--- | :--- |
| 1 | Author | Truy cập chức năng tạo bài tri thức, chọn chủ đề phù hợp và khởi tạo bài viết ở trạng thái bản nháp. |
| 2 | Odoo Knowledge System | Kiểm tra người dùng thuộc nhóm Knowledge Author và tính nhất quán công ty giữa chủ đề được chọn với bài viết. |
| 3 | Author | Nhập tiêu đề, nội dung và các thành phần cấu trúc được hệ thống hỗ trợ. |
| 4 | Author | Đính kèm tệp hoặc khai báo nguồn tham khảo phù hợp với nội dung nếu có. |
| 5 | Author | Khai báo phạm vi truy cập theo quyền được cấp và cấu hình được hỗ trợ, xem trước bài viết và kiểm tra các liên kết. |
| 6 | Odoo Knowledge System | Kiểm tra các ràng buộc dữ liệu của bài viết và Reference; thực hiện sanitize HTML phía server (`sanitize=True`), sau đó lưu bài ở trạng thái `draft`. Hệ thống tự gán `owner_id`, `author_id` và `company_id` theo tài khoản hiện tại. |

## 4. Luồng thay thế (Alternative Flows)

| Mã | Phát sinh tại bước | Tình huống và xử lý |
| :--- | :---: | :--- |
| A1 | 4 | **Không khai báo nguồn tham khảo:** Author có thể tiếp tục tạo bài nháp khi không có Reference bắt buộc theo yêu cầu nghiệp vụ. |
| A2 | 4 | **Liên kết nguồn tham khảo:** Author khai báo nguồn thuộc một trong các loại file, article, case hoặc link. Hệ thống kiểm tra dữ liệu bắt buộc, quan hệ bài viết, phiên bản và công ty tương ứng. |
| A3 | 1 | **Không chọn bài cha:** Author tạo bài ở cấp gốc của cây tri thức nếu cấu trúc nghiệp vụ cho phép. |

## 5. Luồng ngoại lệ & Ca lỗi bắt buộc (Exception Flows)

| Mã | Phát sinh tại bước | Tình huống và xử lý |
| :--- | :---: | :--- |
| E1 | 1, 2 | **Quan hệ cây không hợp lệ hoặc tạo vòng lặp:** Hệ thống từ chối thao tác và giữ nguyên cấu trúc hiện tại. |
| E2 | 2 | **Không đủ điều kiện tạo bài:** Người dùng không thuộc nhóm Knowledge Author hoặc chủ đề được chọn không cùng công ty với bài viết. Hệ thống từ chối thao tác. |
| E3 | 4, 6 | **Reference không hợp lệ:** Khi kiểm tra trước khi lưu, hệ thống phát hiện thiếu attachment đối với nguồn file, thiếu URL đối với nguồn link, sai quan hệ bài viết/phiên bản hoặc không cùng công ty; hệ thống từ chối lưu Reference và thông báo lỗi. |


## 6. Ràng buộc Dữ liệu, Model & Bảo mật liên quan

### 6.1. Model liên quan

| Model | Vai trò |
| :--- | :--- |
| `erp.knowledge.topic` | Quản lý chủ đề và quan hệ cây tri thức. |
| `erp.knowledge.article` | Lưu bài tri thức, tác giả, người chịu trách nhiệm, công ty, chủ đề và trạng thái. |
| `erp.knowledge.article.version` | Lưu thông tin phiên bản của bài tri thức. |
| `erp.knowledge.reference` | Lưu nguồn tham khảo được liên kết với bài viết. |

### 6.2. Trạng thái và ràng buộc

- Bài mới được tạo ở trạng thái `draft`; hệ thống tự gán `author_id` và `owner_id` bằng tài khoản hiện tại, đồng thời gán `company_id` theo công ty hiện tại.
- Không cho phép quan hệ cha-con của bài viết tạo vòng lặp; quan hệ cây chủ đề được quản lý và kiểm tra riêng.
- Việc tạo Reference chịu sự kiểm soát quyền ghi trên bài viết; hệ thống kiểm tra tính hợp lệ và tính nhất quán của Reference với bài viết, phiên bản và công ty. Không đồng nghĩa với việc hệ thống xác nhận quyền đọc tài liệu nguồn bên ngoài.
- Bài nháp không được hiển thị cho Reader chỉ có quyền đọc bài đã xuất bản.
- Nội dung rich text/Markdown phải được xử lý an toàn theo quy tắc nghiệp vụ.
- Quy trình duyệt và xuất bản thuộc luồng `KNW-MF-02`, không thuộc phạm vi chính của Use Case này.
- Các phạm vi `private`, `department`, `company` là yêu cầu nghiệp vụ; cần đối chiếu với triển khai thực tế trước khi kết luận đã hỗ trợ đầy đủ.

## 7. Tiêu chí chấp nhận & Kiểm chứng (`KNW-AC-01`)

**KNW-AC-01:** Người đọc thông thường không nhìn thấy bài nháp qua kết quả tìm kiếm hoặc URL trực tiếp.

| Test Case | Nội dung kiểm chứng | Kết quả mong đợi |
| :--- | :--- | :--- |
| `TC-MF01-01` | Author tạo và lưu bài nháp với thông tin hợp lệ. | Bài được lưu đúng tác giả, người chịu trách nhiệm, chủ đề và công ty. |
| `TC-MF01-02` | Lưu bản nháp chưa hoàn thiện hoặc chưa có nguồn tham khảo. | Hệ thống cho phép lưu nếu không vi phạm trường bắt buộc của thao tác lưu nháp. |
| `TC-MF01-03` | Author tạo bài nháp không khai báo Reference khi không có yêu cầu nguồn bắt buộc. | Hệ thống cho phép lưu bài nháp. |
| `TC-MF01-04` | Tạo quan hệ cha-con có khả năng tạo vòng lặp. | Hệ thống từ chối và giữ nguyên dữ liệu. |
| `TC-MF01-05` | Nhập nội dung có HTML hoặc thành phần không an toàn. | HTML không an toàn được Odoo loại bỏ hoặc xử lý theo cơ chế sanitize; nội dung được lưu không thực thi mã nguy hiểm. |
| `TC-MF01-06` | Tạo Reference có dữ liệu không hợp lệ hoặc khác công ty với bài viết. | Hệ thống từ chối lưu Reference. |
| `TC-MF01-07` | Author liên kết Reference thuộc loại file, article, case hoặc link với bài nháp. | Reference được lưu đúng loại và đáp ứng các trường dữ liệu bắt buộc. |
| `TC-MF01-08` | Reader truy cập bài nháp qua tìm kiếm, URL trực tiếp hoặc RPC. | Hệ thống từ chối truy cập và không làm lộ nội dung bài nháp. |
