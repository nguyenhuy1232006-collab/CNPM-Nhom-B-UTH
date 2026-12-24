# UC-05 — Liên kết, phân loại và lưu trữ tri thức (`KNW-MF-05`)

## 1. Thông tin định danh & Truy vết

| Thuộc tính | Nội dung |
| :--- | :--- |
| **Mã Use Case** | `UC-05` |
| **Tên Use Case** | Liên kết, phân loại và lưu trữ tri thức |
| **Ánh xạ yêu cầu** | `KNW-MF-05` · `KNW-FR-05` · `KNW-RQ-CORE-05` · `KNW-AC-05` |
| **Tài liệu đối chiếu** | Tài liệu giảng viên: `Odoo.zip`, `Odoo/Knowledge/REQUIREMENTS.md` (§5, §6, §8, §10, §12), `Odoo/Knowledge/CUSTOMIZATION.md` (§3, §5), `Odoo/Knowledge/EXAMPLES.md` (§1–3); [SRS.md](../SRS.md) (§4.4, §6.5, bảng truy vết); [ROLE_MATRIX.md](../ROLE_MATRIX.md) (§1–4); [DATA_DICTIONARY.md](../DATA_DICTIONARY.md) (§3–6, §13, §17, §19.2, §19.5, §19.8); [SWD.md](../SWD.md) (§3); [TEMPLATE_USE_CASE.md](TEMPLATE_USE_CASE.md); Jira [OD-17](https://nguyenhuy1232006.atlassian.net/browse/OD-17). |
| **Người phụ trách** | Kim Yến — OD-17 |
| **Actor chính (Primary)** | `Author` (group_knowledge_author), `Editor / Approver` (group_knowledge_editor) |
| **Actor phụ (Secondary)** | `Manager` (group_knowledge_manager, trong thẩm quyền), `Odoo Knowledge System` (erp_knowledge_student), `Local AI Index` (chỉ mục truy xuất hiện hành). Reader tương tác khi mở liên kết hoặc tìm kiếm qua MF-03/MF-06. |
| **Kích hoạt (Trigger)** | Cần tổ chức lại kho tri thức hoặc lưu trữ bài không còn hiệu lực. |
| **Tiền điều kiện (Preconditions)** | 1. Người dùng đã đăng nhập, có nhóm quyền và thẩm quyền theo `company_id`, phạm vi và bản ghi tương ứng.<br>2. Bài tri thức đã tồn tại; dữ liệu đầu vào được xác định. Đối với quyết định lưu trữ bài chia sẻ, phải có đề nghị hợp lệ gắn phiên bản cần rà soát. |
| **Hậu điều kiện (Postconditions)** | **Thành công:** Phân loại và liên kết được cập nhật hợp lệ, không mở rộng quyền; hoặc bài chuyển sang `archived`, giữ lịch sử, lưu lý do/thời điểm/người thực hiện và bảo toàn tham chiếu. Bài lưu trữ không được dùng như hướng dẫn hiện hành trong tìm kiếm hoặc AI.<br>**Thất bại / Từ chối:** Thao tác không hợp lệ bị chặn; dữ liệu đã lưu hợp lệ không bị thay đổi sai; bảo toàn lịch sử, trạng thái và quyền; không lộ metadata ngoài quyền. |

---

## 2. Sơ đồ Use Case & Swimlanes

- **Sơ đồ Use Case tổng quan:** Xem [USE_CASE_OVERVIEW.png](../diagrams/USE_CASE_OVERVIEW.png) (UC-05).
- **Sơ đồ Swimlane chi tiết (Draw.io):** [SWIMLANE_KNW-MF-05.drawio](../diagrams/SWIMLANE_KNW-MF-05.drawio).
- **Các làn sử dụng:** `Author` | `Editor / Manager` | `Odoo Knowledge System` | `Local AI Index`.
- **Phạm vi làn:** Bổ sung `Author` so với ba làn tại OD-17 để thể hiện quyền đề nghị lưu trữ và tự lưu trữ bài Private theo SRS §6.5.2, §6.5.5 và TH-09. `Editor / Manager` thực hiện quyết định trong thẩm quyền, tuân thủ quy tắc chống tự duyệt. Các điểm giao MF-03/MF-06 thể hiện xử lý liên kết/truy xuất tại làn hệ thống. A5 có điểm bắt đầu riêng tại làn Author; không đi qua khâu rà soát của Editor / Manager tại Bước 1–6.

![Swimlane KNW-MF-05](../diagrams/SWIMLANE_KNW-MF-05.png)

---

## 3. Luồng chính (Main Flow / Basic Flow)

Kịch bản chính gồm tổ chức lại bài tri thức và phê duyệt đề nghị lưu trữ bài chia sẻ (Department/Company) hết hiệu lực. Người duyệt phải có thẩm quyền, khác tác giả và người yêu cầu. Nếu chỉ cập nhật phân loại, áp dụng A1. Chủ sở hữu bài Private bắt đầu tại A5, đến Bước 7 để kiểm tra scope và bỏ qua Bước 1–6.

1. **[Editor / Manager]** Mở chức năng quản lý tri thức trong phạm vi được giao. Author cũng được thực hiện các thao tác đã cấp quyền trên bài mình quản lý.
2. **[Odoo Knowledge System]** Kiểm tra ACL, Record Rules, `company_id` và phạm vi; hiển thị bài, chủ đề, từ khóa và liên kết được phép, không lộ dữ liệu ngoài quyền.
3. **[Editor / Manager]** Rà soát chủ đề, từ khóa, các bài liên quan và liên kết đang tồn tại.
4. **[Odoo Knowledge System]** Phát hiện liên kết trùng, không hợp lệ hoặc không khả dụng; xác minh đích và quyền khi sử dụng liên kết. Nếu bất thường, xử lý E1–E3.
5. **[Editor / Manager]** Chỉnh chủ đề, từ khóa và liên kết phù hợp trong thẩm quyền.
6. **[Odoo Knowledge System]** Kiểm tra dữ liệu và quyền phía server trước khi lưu; không đổi scope do thay đổi phân loại. Cập nhật tìm kiếm, điều hướng tương ứng nếu hợp lệ; nếu dữ liệu hoặc quyền không hợp lệ, xử lý E1/E7. **[Editor / Manager]** xác định nhu cầu lưu trữ; nếu không cần, kết thúc theo A1. Quyết định này thuộc người có thẩm quyền, không phải Odoo.
7. **[Author]** Khi có nhu cầu lưu trữ bài chia sẻ không còn hiệu lực, tác giả hoặc người có quyền phù hợp gửi đề nghị qua action `request_archive`, kèm lý do và bài thay thế nếu có. Người đề nghị không được tự duyệt. Với A5, chủ sở hữu mở bài Private của mình, yêu cầu lưu trữ trực tiếp và cung cấp lý do. Odoo kiểm tra scope hiện hành để xử lý A5 mà không qua Editor / Manager. Thao tác Private trái quyền bị chặn theo E7.
8. **[Odoo Knowledge System]** Kiểm tra quyền yêu cầu, company/scope, lý do, phiên bản, và bài thay thế (nếu có: tồn tại, trạng thái phù hợp và không làm lộ quyền). Nếu quyền hoặc dữ liệu đề nghị không hợp lệ, xử lý E7/E8. Không có bài thay thế: A3. Kiểm tra phiên bản gắn với đề nghị và điều kiện chống xử lý trùng trước khi tạo `erp.knowledge.archive.request` ở `pending` trong giao dịch có kiểm soát, gắn bài, phiên bản, người yêu cầu, lý do, thời điểm; không đổi trạng thái bài. Nếu gửi lặp hoặc xảy ra xung đột đồng thời, áp dụng E9 để tránh hiệu ứng nghiệp vụ trùng. Hiển thị đề nghị cho người duyệt đủ thẩm quyền; nếu chưa có người duyệt hợp lệ, áp dụng A6.
9. **[Editor / Manager]** Rà soát đề nghị, phiên bản hiện hành, lý do, bài thay thế nếu có và ảnh hưởng của inbound references (A2 nếu có tham chiếu). Thực hiện với quyền Editor / Approver hợp lệ.
10. **[Editor / Manager]** Quyết định chấp thuận lưu trữ. Nếu từ chối hoặc không có người duyệt hợp lệ: A4/A6.
11. **[Odoo Knowledge System]** Trước khi áp dụng quyết định, kiểm tra lại phía server trong cùng database transaction với Bước 12: đề nghị vẫn ở `pending`, bài ở trạng thái nguồn hợp lệ, quyền người yêu cầu/người quyết định và scope hiện hành, công ty, người quyết định khác tác giả và người yêu cầu, phiên bản hiện hành khớp phiên bản đã rà soát, các điều kiện của bài thay thế. Kiểm soát đồng thời để mỗi đề nghị chỉ có một quyết định có hiệu lực và mỗi bài chỉ được lưu trữ một lần trong cùng vòng đời. Nếu không hợp lệ, xử lý E5–E9; không ghi thẳng state qua RPC.
12. **[Odoo Knowledge System]** Trong cùng giao dịch với Bước 11, ghi nhận quyết định `approved` của đề nghị, người quyết định, lý do và thời điểm; chuyển bài `published → archived` qua action được kiểm soát. Lưu phiên bản được lưu trữ, thời điểm, lý do và bài thay thế (nếu có), ghi audit log theo chính sách; không xóa bài, revision hay tham chiếu lịch sử. Nếu giao dịch thất bại, rollback các thay đổi của giao dịch theo E9; không thực hiện Bước 13–14 như đối với quyết định thành công.
13. **[Odoo Knowledge System]** Cập nhật trạng thái khả dụng của bài đã lưu trữ ở mọi nơi tham chiếu, gồm liên kết, điều hướng và tìm kiếm thông thường; giữ định danh đích và nhãn lịch sử phù hợp theo quyền. Bài thay thế chỉ được cung cấp nếu hợp lệ và người đọc có quyền; không tự chuyển hướng làm lộ dữ liệu. Cập nhật nguồn truy xuất AI, dùng trạng thái/quyền bài gốc làm căn cứ có thẩm quyền.
14. **[Local AI Index]** Cập nhật chỉ mục để loại bài đã lưu trữ khỏi tập truy xuất hiện hành. Nếu chỉ mục chưa đồng bộ, áp dụng E4; quyền và trạng thái bài gốc vẫn là căn cứ lọc.

**Kết quả:** Bài đã lưu trữ không còn được sử dụng như hướng dẫn hiện hành; lịch sử và các tham chiếu giữ nguyên khả năng truy vết theo quyền.

---

## 4. Luồng thay thế (Alternative Flows)

### A1 — Chỉ phân loại/liên kết, không cần lưu trữ *(Rẽ từ Bước 6 · SRS §6.5.3–6.5.4)*

1. **Điều kiện rẽ nhánh:** Editor/Manager xác định bài còn hiệu lực hoặc chỉ cần cập nhật cách tổ chức trong kịch bản chính.
2. **Xử lý:** Odoo lưu thay đổi hợp lệ và cập nhật điều hướng/tìm kiếm; không thay đổi phạm vi hoặc hiệu lực do phân loại.
3. **Kết quả / Điểm hội tụ:** Hoàn tất UC-05 mà không tạo đề nghị lưu trữ; không đi qua Bước 7–14.

### A2 — Bài đang được tham chiếu *(Rẽ từ Bước 9 · SRS TH-02)*

1. **Điều kiện rẽ nhánh:** Có inbound references đến bài cần lưu trữ.
2. **Xử lý:** Odoo hiển thị thông tin tham chiếu được phép cho người có thẩm quyền; Editor đánh giá ảnh hưởng và bài thay thế nếu có. Không xóa vật lý hoặc tự sửa đích lịch sử.
3. **Kết quả / Điểm hội tụ:** Sang Bước 10 để quyết định. Nếu chấp thuận, Bước 12–13 giữ tham chiếu gốc và nhãn hiệu lực phù hợp; nếu từ chối, A4.

### A3 — Không có bài thay thế *(Rẽ từ Bước 8 · SRS TH-03)*

1. **Điều kiện rẽ nhánh:** Không đề xuất bài thay thế.
2. **Xử lý:** Không bắt buộc điền `replacement_article_id`; vẫn kiểm tra các điều kiện còn lại.
3. **Kết quả / Điểm hội tụ:** Hoàn tất Bước 8 rồi sang Bước 9; không tự tạo bài thay thế.

### A4 — Từ chối đề nghị lưu trữ *(Rẽ từ Bước 10 · SRS TH-04)*

1. **Điều kiện rẽ nhánh:** Editor/Approver không chấp thuận đề nghị sau khi rà soát.
2. **Xử lý:** **[Editor / Manager]** Nhập lý do từ chối. **[Odoo Knowledge System]** Kiểm tra thẩm quyền, quy tắc nghiệp vụ, phiên bản và trạng thái `pending`; trong cùng giao dịch, lưu `rejected`, người quyết định, thời điểm, lý do cùng audit. Nếu không hợp lệ, xử lý E5–E7 hoặc E9. Chỉ một quyết định có hiệu lực; lỗi giao dịch không làm thay đổi dữ liệu sai lệch.
3. **Kết quả / Điểm hội tụ:** Kết thúc đề nghị bị từ chối; giữ nguyên hiệu lực bài, không thực hiện archive hoặc loại nguồn hiện hành vì quyết định từ chối.

### A5 — Chủ sở hữu tự lưu trữ bài Private *(Điểm bắt đầu riêng tại Author, hội tụ tại Bước 7 để kiểm tra scope · SRS TH-09)*

1. **Điều kiện rẽ nhánh:** Chủ sở hữu hiện hành mở bài Private của mình và yêu cầu lưu trữ trực tiếp, không cần qua các Bước 1–6 của Editor / Manager. Người thực hiện phải có quyền phù hợp; hệ thống xác minh scope và quyền hiện hành trước khi xử lý.
2. **Xử lý:** Author cung cấp lý do, Odoo kiểm tra quyền chủ sở hữu, company, trạng thái/phiên bản hợp lệ, lưu thời điểm và lý do, bảo toàn nội dung, lịch sử và tham chiếu; không yêu cầu Editor duyệt bài Private. Kiểm tra lại quyền, lý do bắt buộc và xung đột cập nhật trong giao dịch có kiểm soát, không thực hiện lặp thao tác archive; nếu không hợp lệ, xử lý E5, E7–E9.
3. **Kết quả / Điểm hội tụ:** Bài được lưu trữ trong phạm vi cá nhân sau khi kiểm tra điều kiện hợp lệ. Tiếp tục Bước 13–14 đối với dữ liệu liên quan; không làm lộ nội dung Private. Giữ lịch sử và lý do lưu trữ.

### A6 — Chưa có người duyệt hợp lệ *(Rẽ từ Bước 9–10 · ROLE_MATRIX.md §4, chính sách Editor/Manager là tác giả)*

1. **Điều kiện rẽ nhánh:** Chưa có người duyệt khác tác giả/người yêu cầu đủ thẩm quyền.
2. **Xử lý:** **[Odoo Knowledge System]** Giữ đề nghị chờ điều phối, không archive. **[Manager thuộc làn Editor / Manager]** Hỗ trợ điều phối trong thẩm quyền nhưng không tự duyệt hoặc nới quyền. Hệ thống kiểm tra điều kiện người duyệt trước khi tiếp tục.
3. **Kết quả / Điểm hội tụ:** Không archive khi chưa có người duyệt hợp lệ; chỉ quay lại Bước 9 sau khi xác định người duyệt khác tác giả/người yêu cầu đủ thẩm quyền. Nếu chưa có, tiếp tục chờ điều phối.

---

## 5. Luồng ngoại lệ & Ca lỗi bắt buộc (Exception Flows)

### E1 — Liên kết trùng hoặc hỏng *(Rẽ từ Bước 4/6 · SRS TH-01)*

1. **Tình huống lỗi:** Liên kết trùng, không hợp lệ hoặc đích không còn tồn tại.
2. **Xử lý:** Odoo thông báo liên kết cần kiểm tra mà không lộ thông tin ngoài quyền; không tự đổi sang nội dung khác khi chưa có căn cứ, không lưu thay đổi không hợp lệ.
3. **Trạng thái & Truy vết:** Giữ các bản ghi/lịch sử hợp lệ. Người có quyền có thể rà soát lại tại Bước 3–6; không buộc archive chỉ vì link hỏng.

### E2 — Liên kết tới bài đã lưu trữ *(Rẽ từ Bước 4/13 hoặc khi mở liên kết trong MF-03 · SRS TH-05)*

1. **Tình huống lỗi:** Đích liên kết có trạng thái `archived`.
2. **Xử lý:** Odoo hiển thị liên kết không khả dụng đối với mục đích sử dụng hiện hành, không tự trích nội dung cũ. Truy cập lịch sử là thao tác riêng, chỉ được phép khi người dùng có quyền xem lịch sử theo SRS §6.5.4 và Role Matrix, kèm cảnh báo bài đã lưu trữ. Không tiết lộ metadata bị hạn chế hoặc tự mở rộng quyền qua liên kết/bài thay thế.
3. **Trạng thái & Truy vết:** Giữ định danh đích lịch sử; tiếp tục xử lý các tham chiếu khác nếu đang thực hiện Bước 13, hoặc kết thúc yêu cầu mở đích không hợp lệ.

### E3 — Người dùng không có hoặc đã mất quyền truy cập bài đích *(Rẽ từ Bước 2/4/13 hoặc khi mở liên kết trong MF-03 · SRS TH-06)*

1. **Tình huống lỗi:** Quyền đọc bài đích không tồn tại hoặc đã bị thu hồi.
2. **Xử lý:** Odoo kiểm tra lại quyền tại thời điểm sử dụng; trả trạng thái không khả dụng chung cho người không đủ quyền; không lộ tiêu đề, đoạn trích, số lượng hoặc metadata bị hạn chế; không dùng liên kết, URL trực tiếp, RPC hoặc export để vượt quyền.
3. **Trạng thái & Truy vết:** Không cấp lại quyền; giữ định danh tham chiếu lịch sử. Kết thúc thao tác mở không hợp lệ hoặc tiếp tục xử lý các tham chiếu hợp lệ khác tại Bước 13.

### E4 — Chỉ mục AI chưa đồng bộ *(Rẽ từ Bước 14 / điểm giao MF-06 · SRS TH-07; KNW-AC-05)*

1. **Tình huống lỗi:** Bài gốc đã `archived` nhưng chỉ mục hoặc snapshot truy xuất cũ vẫn chứa bài.
2. **Xử lý:** Odoo dùng trạng thái và quyền bài gốc để lọc trước truy xuất và kiểm tra lại ở thời điểm sử dụng/trả kết quả (MF-06). Không cho chỉ mục cũ ghi đè trạng thái gốc; không đưa bài vào kết quả, snippet hoặc dữ liệu hướng dẫn hiện hành; xử lý kết quả hết hiệu lực theo quy tắc MF-06 khi áp dụng.
3. **Trạng thái & Truy vết:** Bài vẫn `archived`; không hoàn tác archive vì chỉ mục chưa đồng bộ; giữ lịch sử và tiếp tục loại nguồn không hợp lệ. Trạng thái đồng bộ chỉ được xác nhận thành công sau khi kiểm tra kết quả cập nhật chỉ mục.

### E5 — Xung đột phiên bản khi lưu trữ *(Rẽ từ Bước 11, A4 hoặc A5 · SRS TH-08)*

1. **Tình huống lỗi:** Phiên bản hiện hành đã thay đổi so với phiên bản được rà soát.
2. **Xử lý:** Chặn quyết định lưu trữ dựa trên phiên bản cũ; thông báo cần rà soát lại phiên bản hiện hành. Không tự thay `version_id` để duyệt bản chưa xem.
3. **Trạng thái & Truy vết:** Giữ nguyên hiệu lực của bài tại thời điểm bị chặn; bảo toàn thông tin đề nghị và ghi nhận sự kiện phù hợp. Chỉ tiếp tục khi phiên bản hiện hành được rà soát lại và điều kiện quyết định đều hợp lệ.

### E6 — Tự duyệt đề nghị lưu trữ bài chia sẻ *(Rẽ từ Bước 11/A4 · SRS §6.5.5; ROLE_MATRIX.md; DATA_DICTIONARY.md §19.5)*

1. **Tình huống lỗi:** Người quyết định là tác giả bài hoặc chính người yêu cầu lưu trữ, kể cả Editor/Manager.
2. **Xử lý:** Chặn trên server; quyền kế thừa không thay thế quy tắc chống tự duyệt. Không cho sửa trường state/decider trực tiếp.
3. **Trạng thái & Truy vết:** Không archive và không tạo quyết định phê duyệt hợp lệ; giữ yêu cầu để người khác đủ thẩm quyền xử lý/điều phối (A6).

### E7 — Quyền, phạm vi hoặc công ty không hợp lệ *(Rẽ từ Bước 2/6/8/11, A4 hoặc A5 · SRS §6.5.4–6.5.5; ROLE_MATRIX.md; DATA_DICTIONARY.md §19.5)*

1. **Tình huống lỗi:** Không đủ quyền; sai company/department; truy cập Private trái quyền; hoặc scope/quyền đã thay đổi trước quyết định.
2. **Xử lý:** Chặn action ở server và không lộ dữ liệu; khi scope hoặc access rights của đề nghị bài chia sẻ thay đổi trước phê duyệt, từ chối đề nghị theo Data Dictionary §19.5. Không cấp quyền thông qua `sudo()`.
3. **Trạng thái & Truy vết:** Không cập nhật nội dung hoặc archive trái quyền; ghi nhận sự kiện theo chính sách audit, không ghi thông tin nhạy cảm ngoài phạm vi.

### E8 — Thiếu lý do lưu trữ hoặc bài thay thế không hợp lệ *(Rẽ từ Bước 8/11 hoặc A5 đối với lý do · SRS §6.5.5 và TH-09)*

1. **Tình huống lỗi:** Lý do đề nghị hoặc lý do tự lưu trữ Private trống; hoặc bài thay thế đã chọn trong đề nghị không tồn tại/không có trạng thái phù hợp/không đáp ứng điều kiện quyền.
2. **Xử lý:** Yêu cầu bổ sung lý do hoặc rà soát lại bài thay thế trên server; không tự chọn hoặc chuyển hướng đến bài khác. Bài thay thế không bắt buộc (A3).
3. **Trạng thái & Truy vết:** Không tạo hoặc áp dụng đề nghị không hợp lệ, không tự lưu trữ Private khi thiếu lý do; giữ trạng thái bài và tham chiếu, quay lại bước đề nghị/rà soát hoặc A5 khi dữ liệu được sửa hợp lệ.

### E9 — Xử lý trùng, quyết định đồng thời hoặc lỗi giao dịch *(Rẽ từ Bước 8, 11–12, A4 hoặc A5 · Odoo/Knowledge/REQUIREMENTS.md §8, §12; Odoo/Knowledge/EXAMPLES.md §1–3; DATA_DICTIONARY.md §13)*

1. **Tình huống lỗi:** Cùng một thao tác đề nghị/lưu trữ được gửi lại; hai người duyệt hoặc hai phiên làm việc đồng thời quyết định trên cùng đề nghị; bài đã được lưu trữ hợp lệ bởi thao tác khác trước khi lưu quyết định; hoặc lỗi xảy ra giữa các bước ghi dữ liệu trong giao dịch.
2. **Xử lý:** Odoo kiểm tra quyền hiện hành, trạng thái và dữ liệu gốc ở server; thực hiện kiểm soát đồng thời và chống hiệu ứng trùng trong database transaction. Chỉ cho phép một quyết định có hiệu lực trên đề nghị còn `pending` và không lưu trữ lại bài đã `archived`. Chặn thao tác xung đột hoặc lặp, thông báo tải lại/rà soát trạng thái hiện hành theo quyền; không tạo thêm đề nghị cho cùng một lần gửi hợp lệ. Nếu phiên bản thay đổi, xử lý E5; nếu scope/quyền không hợp lệ, xử lý E7.
3. **Trạng thái & Truy vết:** Giữ kết quả hợp lệ đã được ghi nhận; không ghi đè quyết định trước đó, không tạo thêm lần chuyển trạng thái hoặc hiệu ứng nghiệp vụ trùng. Nếu giao dịch thất bại, rollback phần thay đổi của giao dịch đó; trả trạng thái thất bại và không kích hoạt cập nhật chỉ mục. Cơ chế nhận diện lần gửi lặp và lựa chọn phương thức khóa cụ thể được xác định ở thiết kế kỹ thuật.

---

## 6. Ràng buộc Dữ liệu, Model & Bảo mật liên quan

### 6.1. Models Odoo 19 tham gia

| Model | Dữ liệu/ràng buộc theo Data Dictionary |
| :--- | :--- |
| `erp.knowledge.article` | §4: `topic_id`, `owner_id`, `author_id`, `scope`, `state`, `current_version_id`, `lock_version`, `archived_at`, `archive_reason`, `replacement_article_id`, `company_id`. |
| `erp.knowledge.article.version` | §5: phiên bản và lịch sử; đối chiếu phiên bản được rà soát; không ghi đè lịch sử. |
| `erp.knowledge.topic` | §3: chủ đề phân cấp; kiểm tra cây không chu trình, company và quyền. |
| `erp.knowledge.tag` | §19.2: danh mục từ khóa trong phạm vi quyền, không tự thay scope. |
| `erp.knowledge.article.link` | §6: `source_article_id`, `target_article_id`, `target_type`, `active`, `company_id`; kiểm tra ACL, hiệu lực đích và tham chiếu khi mở; không tạo Model link trùng tên. |
| `erp.knowledge.archive.request` | §19.5: `article_id`, `version_id`, `requester_id`, `reason`, `replacement_article_id` (không bắt buộc), `state`, `decider_id`, `decision_reason`, `requested_at`, `decided_at`, `company_id`. Tạo qua action, không cho tự duyệt. |
| `erp.knowledge.audit.log` | §19.8: nhật ký append-only qua thao tác server có kiểm soát; người thao tác, sự kiện, thời điểm, trạng thái trước/sau, lý do; không lộ bí mật. |

Local AI Index là thành phần tích hợp truy xuất; trạng thái và quyền của bài gốc trên Odoo là căn cứ quyết định hiệu lực.

### 6.2. Chuyển đổi trạng thái

- Bài chia sẻ: `published → archived` khi chấp thuận hợp lệ (SWD §3.1). Nếu từ chối hoặc bị chặn, không đổi trạng thái bài vì thao tác đó.
- Đề nghị lưu trữ: `pending → approved` hoặc `pending → rejected` theo quyết định hợp lệ, mỗi đề nghị chỉ có một quyết định có hiệu lực. Data Dictionary §19.5 cũng liệt kê `cancelled` nhưng UC-05 không tự định nghĩa quy trình hủy.
- Phiên bản: bảo toàn lịch sử, định danh và nguồn. Trạng thái `archived` thuộc Model bài viết, không phải Model phiên bản (SWD §3).
- Đối với Private, chủ sở hữu tự lưu trữ theo SRS §6.5.2, TH-09 và Role Matrix; chi tiết trạng thái nguồn và phiên bản đầu vào theo điểm thiết kế tại mục 6.4.

### 6.3. Quy tắc bảo mật & phân quyền bắt buộc

- Kiểm tra ACL, Record Rules, phạm vi, company/department, quyền sở hữu và thẩm quyền ở server; kiểm tra lại khi quyết định, mở URL, RPC, export và sử dụng nguồn AI.
- Quyền CRUD không thay thế kiểm tra action nghiệp vụ. Không viết trực tiếp state/decider để vượt quy trình; không dùng `sudo()` để lách quyền.
- Author chỉ thao tác trên bài mình sở hữu/quản lý hợp lệ; Private chỉ chủ sở hữu. Editor/Manager không tự được đọc bài Private người khác; không tự duyệt bài mình tạo hoặc đề nghị của mình.
- Topic/Tag/Link không cấp thêm quyền; kiểm tra nguồn/bài đích độc lập. Bảo toàn lịch sử mà không lộ nội dung, tên, snippet hay metadata vượt quyền.
- Không cấp quyền xóa vật lý tương tác đối với dữ liệu có truy vết; không xóa tham chiếu và không tự thay đích lịch sử.
- Audit qua server, giữ lý do, người thao tác, thời điểm và trạng thái trước/sau phù hợp; không ghi bí mật/PII không cần thiết.
- Bảo đảm toàn vẹn, chống hiệu ứng trùng và kiểm soát đồng thời khi tạo đề nghị/quyết định lưu trữ; thao tác ghi dữ liệu bài, quyết định và audit liên quan phải nhất quán trong cùng giao dịch. Khi dữ liệu gốc hoặc chỉ mục không đồng bộ, truy xuất phải kiểm tra trạng thái/quyền bài gốc (E4); xác nhận trạng thái đồng bộ dựa trên kết quả cập nhật chỉ mục.
- Odoo là nguồn thẩm quyền đối với trạng thái và quyền. AI chỉ dùng bài hiện hành đã công bố, đủ quyền và đúng phiên bản; lọc trước và kiểm tra lại trước trả kết quả, không dùng dữ liệu stale để bỏ qua archive.

### 6.4. Điểm thiết kế cần làm rõ & đề xuất xử lý

Các đề xuất sau chờ phê duyệt trước khi triển khai Model, action và kiểm thử chi tiết. Phạm vi nghiệp vụ hiện hành tuân theo SRS, SWD, Data Dictionary và `KNW-RQ-CORE-05`.

#### 6.4.1. Trạng thái nguồn khi lưu trữ bài Private (A5)

- **Căn cứ:** SRS §6.5.2 và §6.5.6 (TH-09) cho phép chủ sở hữu tự lưu trữ bài Private. SWD §3.1 chỉ mô tả `draft → published` và `published → archived`. Data Dictionary §4 quy định bài mới có trạng thái `draft` và Model bài có ba trạng thái `draft`, `published`, `archived`.
- **Điểm chưa rõ và ảnh hưởng:** Chưa xác định bài Private đang ở `draft` có được chuyển trực tiếp sang `archived` hay không. Điều này ảnh hưởng điều kiện thực hiện và ca kiểm thử A5; không được suy ra rằng bài Private phải được công bố trước khi lưu trữ.
- **Đề xuất:** Bổ sung chuyển đổi có điều kiện `draft → archived` riêng cho bài Private; giữ `published → archived` theo SWD đối với bài ở trạng thái công bố, nếu các điều kiện tương ứng được đáp ứng. Action trực tiếp phải kiểm tra chủ sở hữu hiện hành, scope Private, công ty, thẩm quyền, trạng thái, lý do và xung đột cập nhật ở server; không công bố hoặc thay đổi scope để lưu trữ. Không thực hiện lại archive đối với bài đã `archived`. Giữ lịch sử và ghi audit theo chính sách.
- **Cần thống nhất:** Phê duyệt tập trạng thái nguồn hợp lệ của A5, cập nhật SWD §3.1 nếu chấp nhận chuyển đổi mới; bổ sung ca kiểm thử theo trạng thái sau khi thiết kế được thống nhất.

#### 6.4.2. Lưu trữ bài Private chưa có phiên bản hiện hành (A5)

- **Căn cứ:** Data Dictionary §4 cho phép `article.current_version_id` trống, nhưng §19.5 yêu cầu `archive.request.version_id` bắt buộc và cấm người yêu cầu tự duyệt. SRS TH-09 cho phép chủ sở hữu trực tiếp lưu trữ bài Private, không phải qua quyết định của Editor/Approver.
- **Điểm chưa rõ và ảnh hưởng:** Chưa quy định có phải tạo `erp.knowledge.archive.request` cho thao tác trực tiếp hay không. Nếu bắt buộc tạo đề nghị cho bài chưa có phiên bản hiện hành, không có giá trị `version_id` hợp lệ để lấy từ `current_version_id`. Việc này ảnh hưởng Model, action, truy vết và kiểm thử A5.
- **Đề xuất:** Sử dụng action lưu trữ trực tiếp có kiểm soát riêng cho chủ sở hữu bài Private, không bắt buộc tạo `archive.request`. Ghi lý do, thời điểm và người thao tác qua dữ liệu bài và audit log theo Data Dictionary §4, §19.8; giữ nguyên nội dung, các phiên bản đã tồn tại và tham chiếu lịch sử. Kiểm tra cập nhật đồng thời dựa trên `lock_version` nếu chưa có `current_version_id`; nếu có phiên bản hiện hành, đối chiếu phiên bản đó trước khi lưu trữ. Không tạo phiên bản giả, không tự ghi quyết định `approved` và không nới ràng buộc `version_id` của đề nghị lưu trữ bài chia sẻ.
- **Cần thống nhất:** Xác nhận action, cơ chế kiểm tra đồng thời và dữ liệu audit của trường hợp Private chưa có phiên bản hiện hành; không áp dụng đề xuất này cho Department/Company.

#### 6.4.3. Trạng thái đề nghị sau Version Conflict (E5)

- **Căn cứ:** SRS §6.5.6 (TH-08) cấm lưu trữ dựa trên quyết định áp dụng cho phiên bản cũ chưa được kiểm tra lại. Data Dictionary §19.5 quy định các trạng thái `pending`, `approved`, `rejected`, `cancelled` và yêu cầu từ chối đề nghị nếu scope hoặc quyền thay đổi trước phê duyệt; chưa quy định trạng thái riêng khi chỉ xảy ra xung đột phiên bản.
- **Điểm chưa rõ và ảnh hưởng:** Chưa xác định vòng đời tiếp theo của đề nghị đang `pending` khi phiên bản hiện hành khác `version_id` đã gửi duyệt; ảnh hưởng trạng thái đề nghị, thao tác rà soát lại và kết quả mong đợi của kiểm thử E5.
- **Đề xuất:** Nếu chỉ có Version Conflict, giữ đề nghị ở `pending`, chặn quyết định và thông báo cần rà soát lại; giữ nguyên hiệu lực bài và thông tin phiên bản gắn với đề nghị cũ. Không tự cập nhật `version_id`, không tự phê duyệt và không duyệt lại đề nghị dựa trên phiên bản không còn khớp. Nếu cần tiếp tục lưu trữ phiên bản mới, đề xuất gửi đề nghị mới gắn đúng phiên bản được rà soát; cách đóng đề nghị cũ và điều kiện chuyển sang `cancelled` cần được thống nhất riêng. Nếu scope hoặc quyền đã thay đổi, áp dụng E7 theo Data Dictionary §19.5, không giữ `pending` theo đề xuất này.
- **Cần thống nhất:** Quy tắc chuyển trạng thái sau xung đột, quy trình gửi đề nghị mới và cách kết thúc đề nghị cũ; chỉ bổ sung tiêu chí kiểm thử trạng thái cụ thể sau khi thiết kế được phê duyệt.

#### 6.4.4. Truy vết yêu cầu và Actor tổng quan

- **Mã RQ:** `Odoo/Knowledge/REQUIREMENTS.md` §12 và SRS §6.5.1, bảng truy vết đều xác định `KNW-RQ-CORE-05` là liên kết, phân loại, lưu trữ và inbound references. Data Dictionary §17 lại gán mã này cho version history và audit. Giữ mã RQ đúng theo yêu cầu gốc và SRS trong UC-05; đề xuất đồng bộ bảng truy vết Data Dictionary, không thay đổi mã yêu cầu.
- **Actor:** OD-17 nêu ba làn; sơ đồ Use Case tổng quan trên nhánh `main` hiện liên kết UC-05 trực tiếp với Editor/Approver, chưa thể hiện quan hệ của Author với UC-05. SRS §6.5.1–6.5.2 và TH-09, Role Matrix §4 xác định quyền đề nghị/tự lưu trữ của Author trong phạm vi tương ứng. UC-05 bổ sung làn Author, giữ làn Editor / Manager theo OD-17 và giới hạn điều phối cho Manager. Cần thống nhất quan hệ Actor–Use Case và số làn với sơ đồ Use Case tổng quan trước khi cập nhật tài liệu dùng chung.

**Phạm vi đặc tả hiện tại:** A5 mô tả kiểm tra điều kiện hợp lệ trước khi tự lưu trữ; E5 mô tả chặn lưu trữ khi có xung đột phiên bản và yêu cầu rà soát lại. Swimlane không quy định trạng thái nguồn bổ sung, không bắt buộc tạo đề nghị cho bài Private và không ấn định trạng thái của đề nghị sau Version Conflict. Các phương án tại mục này được giữ riêng để tránh đưa thiết kế chưa chốt vào Main Flow, Alternative Flow, Exception Flow hoặc tiêu chí kiểm thử đã xác định.

---

## 7. Tiêu chí chấp nhận & Kiểm chứng (`KNW-AC-05`)

**Tiêu chí gốc (`KNW-AC-05`, `Odoo/Knowledge/REQUIREMENTS.md` §6):** Bài lưu trữ không được AI dùng như hướng dẫn hiện hành.

| Mã kiểm thử | Tình huống kiểm chứng | Nhánh tương ứng | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| `TC-MF05-01` | Người có quyền cập nhật chủ đề và từ khóa | Main 1–6 / A1 | Cập nhật thành công, không tự mở rộng quyền truy cập. |
| `TC-MF05-02` | Tạo liên kết trùng hoặc không hợp lệ | E1 | Phát hiện và thông báo phù hợp; không tự đổi đích. |
| `TC-MF05-03` | Mở liên kết tới bài ngoài phạm vi quyền | E3 | Không truy cập hoặc lộ nội dung, metadata bị giới hạn. |
| `TC-MF05-04` | Tác giả đề nghị lưu trữ bài Company hoặc Department | Main 7–9 | Đề nghị tới người duyệt có thẩm quyền; chưa archive. |
| `TC-MF05-05` | Tác giả cố tự duyệt lưu trữ bài đã chia sẻ | E6 | Từ chối; không chuyển bài sang archived. |
| `TC-MF05-06` | Đề nghị không có bài thay thế | A3 | Vẫn xử lý nếu các điều kiện khác hợp lệ. |
| `TC-MF05-07` | Lưu trữ bài đang có tham chiếu | A2 / Main 12–13 / E2 | Bảo toàn tham chiếu, hiển thị không khả dụng cho mục đích hiện hành. |
| `TC-MF05-08` | Editor từ chối đề nghị | A4 | Giữ hiệu lực và lưu người quyết định, thời điểm, lý do. |
| `TC-MF05-09` | Duyệt lưu trữ thành công | Main 10–14 | Lưu trạng thái, phiên bản, người quyết định, thời điểm, lý do; bảo toàn lịch sử. |
| `TC-MF05-10` | Tìm kiếm thông thường sau lưu trữ | Main 13 / giao MF-03 | Bài không xuất hiện như hướng dẫn hiện hành. |
| `TC-MF05-11` | AI truy xuất khi chỉ mục chưa đồng bộ | E4 | Bài đã lưu trữ bị loại qua kiểm tra trạng thái/quyền bài gốc. |
| `TC-MF05-12` | Chủ sở hữu lưu trữ bài Private | A5 | Bắt đầu trực tiếp từ Author, không qua Editor / Manager; lưu trữ trong phạm vi cá nhân, giữ lịch sử và lý do/audit. |
| `TC-MF05-13` | Phiên bản thay đổi trước xác nhận lưu trữ | E5 | Phát hiện xung đột, chặn archive và yêu cầu kiểm tra lại. |

**Ca kiểm chứng bổ sung theo yêu cầu toàn vẹn §8, §12 (ngoài 13 mã kiểm thử gốc của SRS §6.5.7):**

| Mã kiểm thử | Tình huống kiểm chứng | Nhánh tương ứng | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| `TC-MF05-14` | Hai Editor đủ quyền đồng thời chấp thuận/từ chối cùng đề nghị, hoặc hai thao tác cùng lưu trữ một bài | E9 / Bước 11–12 / A4 | Chỉ một quyết định/lần chuyển trạng thái lưu trữ có hiệu lực; trạng thái bài, đề nghị và audit nhất quán, thao tác còn lại không ghi đè kết quả. |
| `TC-MF05-15` | Gửi lại cùng lần đề nghị lưu trữ; lặp action archive hoặc mô phỏng lỗi trong giao dịch | E9 / Bước 8, 11–12 / A5 | Không tạo hiệu ứng nghiệp vụ trùng; giao dịch lỗi rollback thay đổi của chính nó, trả trạng thái thất bại và không kích hoạt cập nhật chỉ mục. |

Đối chiếu SRS §6.5.6: TH-01→E1; TH-02→A2; TH-03→A3; TH-04→A4; TH-05→E2; TH-06→E3; TH-07→E4; TH-08→E5; TH-09→A5. Các ca bổ sung E7, E8, A6 được truy vết theo Role Matrix và các ràng buộc nghiệp vụ trong Test Plan; E9 được truy vết qua TC-MF05-14–15 theo yêu cầu toàn vẹn của đề bài, không gán mã TH mới của SRS.

UAT và Automated Tests sử dụng người dùng thường ở nhiều công ty, kiểm tra trực tiếp action/URL/RPC và dữ liệu gốc thay vì chỉ dựa vào thông báo UI. Bảng trên là kết quả mong đợi; chưa ghi nhận kết quả thực thi.
