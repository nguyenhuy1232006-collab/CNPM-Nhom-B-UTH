# TEST PLAN UAT — Odoo 19 Knowledge

| Thuộc tính | Nội dung |
|---|---|
| Dự án | CNPM Nhóm B — Odoo 19.0 Community, add-on `erp_knowledge_student` |
| Jira | [OD-17](https://nguyenhuy1232006.atlassian.net/browse/OD-17) — Sprint 2 |
| Người lập | Kim Yến |
| Ngày lập | 25/12/2026 |
| Baseline | `main` tại `304ff035bd171d455dd02628c703e4a8abeffdc2`|
| Trạng thái | Test Design — chưa thực thi kiểm thử |

## 1. Mục đích, phạm vi và nguyên tắc

Kế hoạch kiểm thử end-to-end bao phủ 7 luồng KNW-MF-01..07, toàn bộ FR/AC tương ứng, 5 RQ-CORE và 20 RQ AI. Phạm vi gồm phân quyền phía server, dữ liệu và phiên bản, giao dịch, tích hợp nội bộ và điều kiện nghiệm thu AI. Tài liệu là căn cứ truy vết Automated Tests; nghiệm thu dựa trên độ bao phủ điều kiện và bằng chứng thực thi của phiên bản hệ thống tương ứng.

- 95 ca cho 5 MF nghiệp vụ nền; 60 ca tích hợp AI (30 cho từng task), 7 ca kiểm chứng dữ liệu/mô hình/thực nghiệm; 6 ca bổ sung yêu cầu dùng chung. Tổng **168 mã Test Case** (phạm vi thiết kế). Mỗi mã TC được tính một lần; các biến thể được ghi riêng khi thực thi.
- Giữ mã TC-MF02..05 và TC-MF06..07 có sẵn trong SRS; giữ TC-MF05-14..15 từ UC-05. MF-01 được cấp mã mới từ các điều kiện SRS §6.1.8. Các mã bổ sung thuộc Test Plan; mã trong tài liệu nguồn được bảo toàn.
- Yêu cầu giảng viên là căn cứ ưu tiên; policy nghiệp vụ được áp dụng theo đặc tả nhóm phù hợp với đề bài. Các sai khác chưa chốt được ghi tại §11; biến thể phụ thuộc quyết định chưa thống nhất có trạng thái BLOCKED cho đến khi xác định Expected Result.
- Xác nhận triển khai, huấn luyện mô hình, dữ liệu và các Gate bằng bằng chứng tương ứng. Ca thiếu model, adapter hoặc fixture được ghi BLOCKED. Contract test sử dụng mock được ghi nhận riêng, không thay thế nghiệm thu end-to-end.

## 2. Tài liệu tham chiếu

| Nguồn | Phần đối chiếu |
|---|---|
| Tài liệu giảng viên, `Odoo.zip`: `Odoo/Knowledge/REQUIREMENTS.md` | §3–10, §12 RQ-CORE-01..05, §13 AI-01/02 RQ-01..10, AC-01..07 |
| `Odoo/Knowledge/CUSTOMIZATION.md`, `EXAMPLES.md`, `Odoo/CUSTOMIZATION_GUIDE.md` | Hợp đồng kỹ thuật, fixture, kiểm tra quyền/action/transaction, install/upgrade |
| `Odoo/AI_REQUIREMENTS_STANDARD.md` | DATA-01..04, EXP-01..04, SYS-01..05, LOCAL-01..03, ngưỡng chất lượng và G0..G4 |
| [SRS.md](SRS.md), [ROLE_MATRIX.md](ROLE_MATRIX.md) | SRS §2.5, §3–8; Role Matrix §1–6 (SEC-KNW-01..32) |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md), [SWD.md](SWD.md), [DEPLOYMENT.md](DEPLOYMENT.md) | Ràng buộc model, state, transaction, chiến lược kiểm thử §11 của SWD, môi trường triển khai |
| [UC-02](use_cases/UC-02_KNW-MF-02.md), [UC-05](use_cases/UC-05_KNW-MF-05.md), [UC-07](use_cases/UC-07_KNW-MF-07.md) | Use Case, Main/Alternative/Exception, Test Case liên quan |
| [experiment_protocol.md](experiment_protocol.md), [LABELING_GUIDE.md](LABELING_GUIDE.md), [dataset_manifest.json](../ai/data/dataset_manifest.json) | Baseline, dữ liệu/nhãn, ngưỡng, annotation, split và bằng chứng G1 |

Tại baseline ở bảng định danh, nhánh `main` có SRS, SWD, Role Matrix, Data Dictionary và smoke test; chưa ghi nhận SWP.md/SWT.md hoặc TEST_PLAN.md riêng. Trước khi kiểm thử phiên bản mới, đối chiếu thay đổi tài liệu và mã nguồn. Xác minh API, XML ID và tên field theo implementation thực tế.

## 3. Chiến lược kiểm thử và môi trường

- **Static review:** kiểm tra FR/MF/RQ/AC, role, state, source, snapshot, schema, traceability; cập nhật Open Issues.
- **Unit/contract:** Odoo TransactionCase/HttpCase hoặc test tương đương cho constraint, ORM/action, ACL/record rules, idempotency; mock chỉ cho lỗi/hợp đồng có ghi chú.
- **Integration/System:** Odoo + PostgreSQL, nguồn/file nội bộ, Local AI worker/index; kiểm UI, URL, RPC, export/download, queue, concurrent sessions, transaction và stale data. Dùng ordinary users (không dùng superuser/sudo để vượt kiểm tra). Admin/QA chỉ tạo fixture, thay đổi quyền và chèn lỗi hợp lệ trong DB test.
- **UAT:** người có vai trò nghiệp vụ thực hiện tình huống với đầu vào thực tế hoặc fixture hợp lệ, đối chiếu kết quả và xác nhận nghiệp vụ. Đánh giá mô hình AI độc lập với UAT hành vi. Các mã Test Case là căn cứ xây dựng và truy vết Automated Tests.
- **Môi trường mục tiêu:** Odoo 19.0 Community, PostgreSQL theo compose/DEPLOYMENT được nhóm chốt (SRS dự kiến PostgreSQL 15), module `base, mail`; local AI artifacts do nhóm vận hành, Docker/network allowlist và deny-egress. Ghi Odoo/DB image thực tế, Git SHA, phiên bản Python/package, DB seed, endpoint nội bộ, model/checkpoint/schema/hash, phần cứng, múi giờ và thời điểm kiểm thử vào Execution Record. Không dùng database production hoặc dữ liệu PII thật. Xác minh cài mới/nâng cấp và actions/routes thực tế trước thực thi.
- **Dữ liệu:** fixture dưới đây là dữ liệu QA tổng hợp, tách biệt với dataset đánh giá độc lập của model. Reset hoặc clone DB test giữa các tình huống thay đổi quyền hoặc trạng thái để bảo toàn tiền điều kiện của các ca khác. Các ca concurrency phải dùng hai transaction/session thực với barrier; fault injection chỉ trong test riêng, xác nhận rollback, không sửa DB sản xuất.

### 3.1. Fixture và ký hiệu role dùng chung

Các mã dưới đây là định danh logic cho fixture, không phải XML ID/ID database thực. QA ánh xạ vào data/ACL thực tế sau khi module được triển khai.

| Ký hiệu | Dữ liệu hoặc role |
|---|---|
| C1, C2; D1, D2 | Hai company độc lập; D1/D2 là hai department trong C1. Khi cần khác company, dùng C2 với department riêng. |
| R1, R2, R3 | Reader C1/D1, C1/D2, C2 tương ứng; không có Author. Quyền thực tế phải xét theo scope/company/group hiện hành. |
| A1, A2 | Hai Author C1 khác nhau; A1 owner bài; A2 không có quyền Private A1. Ca cần A2 được giao sửa shared phải cấu hình giao hợp lệ riêng. |
| E1, E4 | Editor khác A1 và requester, đủ thẩm quyền C1/D1 theo fixture; E4 là reviewer thứ hai. |
| E2, E3 | Editor ngoài phạm vi department hoặc company của yêu cầu. |
| M1 | Manager C1 có quyền điều phối và báo cáo trong thẩm quyền; không tự đọc Private/snapshot/raw logs ngoài quyền. |
| EA, MA | Editor/Manager đồng thời là author hoặc requester của bài test, để kiểm tra chống tự duyệt. |
| U0, Portal/Public | User thường không nhóm Knowledge và user portal/public; không có quyền truy cập dữ liệu Knowledge hạn chế. |
| QA, DevOps, AI, worker | Người thực hiện kiểm thử, quản trị test và tác vụ nội bộ; không mặc định được cấp quyền đọc nghiệp vụ. Worker dùng context requester + policy server. |
| T1, T1b, T2, T3 | Topic hợp lệ C1/D1; T1b là topic khác cũng được phép; T2 ngoài phạm vi đóng góp A1, T3 tại C2. |
| DRAFT1, Dpriv | DRAFT1 là bài nháp fixture; Dpriv là bài Private của A1. |
| P1, P2, P3 | Bài Published Company C1, Department C1/D1, Company C2. V1/V2/V3 biểu thị thứ tự revision trong từng bài; cố định current/historical theo tiền điều kiện từng ca. |
| F1, Fpriv, SRC-Q1 | File nguồn có quyền; file nguồn riêng tư A1 đọc được nhưng R1/E1 không; SRC-Q1 là tài liệu/quy định cần dẫn nguồn trong fixture. |
| S1, Sopen, Sunc, S_PII, S_mix, S_conflict, S_workaround | Case đã giải quyết có xác nhận và version nguồn, case mở/chưa xác nhận, cùng biến thể PII giả, thread hỗn hợp, nguồn mâu thuẫn hoặc workaround đã xác nhận. |
| Q1, Qno, P7 | Câu hỏi có căn cứ hoặc no-answer đã được review; P7 là AI-02 proposal fixture. k/threshold/candidate pool theo protocol khóa, không tự đặt ngưỡng. |

### 3.2. Entry/exit criteria

Điều kiện bắt đầu (Entry): review thiết kế cần FR/MF/RQ/AC, policy hiện hành, baseline tài liệu, TC và ma trận truy vết. Thực thi từng ca cần module/chức năng hoạt động, môi trường đã ghi nhận, fixture hợp lệ, role và nguồn phù hợp. Với model, cần G0/G1 đã chốt, checkpoint qua G2 và local artifacts đủ điều kiện. Ca chưa đủ điều kiện ghi BLOCKED, kèm lý do và người phụ trách phụ thuộc. Có thể thực hiện static review, unit test và contract test trước khi model AI sẵn sàng; không tính các ca này là E2E.

Exit đề xuất cho UAT: toàn bộ AC/RQ có bằng chứng tương ứng, ≥30 ca tích hợp mỗi chức năng AI đã chạy đúng chuẩn SYS-05 để nghiệm thu AI; mọi lỗi bảo mật, toàn vẹn, bypass, mất dữ liệu nghiêm trọng phải xử lý và retest. Ca BLOCKED/FAIL hoặc phụ thuộc chưa xác nhận được báo rõ, không tính Pass. Đánh giá AI còn cần đủ G0..G4, dữ liệu, checkpoints, baseline/ablation, ngưỡng khóa, bằng chứng offline và lỗi thực; không nghiệm thu chỉ vì UI demo hoạt động. Người có thẩm quyền review xác nhận release theo điều kiện đã thống nhất; không tự đặt ngưỡng ngoại lệ hoặc kết luận GO.

## 4. Quy ước ca kiểm thử

Mỗi hàng có mã, mục tiêu, role, tiền điều kiện, input, bước thực hiện và Expected Result. Dùng tiền điều kiện chung §3.1 cộng với điều kiện từng hàng. Tại ngày lập, mọi ca mặc định **Not Run**; các ca kiểm chứng model (TC-MF06-13..16, TC-MF07-16..18) thuộc evidence/experiment, không tính vào 30 ca tích hợp/task. Các ca có biến thể cần ghi từng kết quả con; khi actual khác expected, ghi Defect; nếu policy chưa xác định, ghi BLOCKED.

Bằng chứng cơ bản cho mỗi ca: ID test và biến thể, Git SHA/build/env, data IDs (không lộ PII), user/company, steps, expected/actual, status và evidence path. Ca bảo mật phải có response server/ORM hoặc RPC và trạng thái bản ghi; ca concurrency có log hai session/transaction; ca AI có run/model/source/version/ACL trace, network evidence khi phù hợp. Các kiểm chứng lọc quyền trước retrieval, transaction, huấn luyện và an toàn mạng cần bằng chứng kỹ thuật ngoài screenshot.

## 5. Test Cases chi tiết


### 5.1 KNW-MF-01 — Soạn bài tri thức có cấu trúc (16 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF01-01` | Tạo bài nháp có cấu trúc | A1 | T1 đang hoạt động; A1 có quyền đóng góp. | Tiêu đề "Quy trình bàn giao"; Markdown có heading, danh sách, bảng, ví dụ; F1 được phép. | Chọn T1; nhập tiêu đề/nội dung, gắn F1 và chọn scope Private; mở preview; lưu và đọc lại bằng A1. | Có một bài draft, đúng title/topic/company/author/owner, cấu trúc hiển thị an toàn và reference F1 giữ nguyên quyền; không xuất hiện cho Reader. |
| `TC-MF01-02` | Thiếu thông tin nhận diện bắt buộc | A1 | Có quyền tạo draft tại T1. | Lần lượt bỏ tiêu đề, topic; cố gửi owner/company không hợp lệ. | Thử lưu từng bộ input qua UI và action/RPC; tải lại danh sách bài. | Server từ chối input không hợp lệ, báo trường cần sửa; không tạo bài mồ côi hay giả danh owner/company. Không suy ra quy tắc body trống (OI-01). |
| `TC-MF01-03` | Lưu nội dung chưa hoàn chỉnh | A1 | Được tạo bài tại T1. | Title/topic hợp lệ, body Markdown một đoạn chưa hoàn thiện. | Lưu bản nháp; đóng và mở lại bằng A1. | Draft còn nguyên nội dung chưa hoàn chỉnh; không publish hoặc tự tạo review request. |
| `TC-MF01-04` | Đánh dấu thiếu nguồn cần thiết | A1 | Fixture có một quy định nội bộ cần dẫn nguồn đã được người review xác định. | Body viện dẫn quy định SRC-Q1 nhưng bỏ reference SRC-Q1. | Lưu draft; mở lại và xem thông tin cần bổ sung. | Draft được bảo toàn; có dấu hiệu cần bổ sung nguồn theo MF-01; không coi là đủ điều kiện công bố. Tiêu chí xác định nguồn và UI còn OI-02. |
| `TC-MF01-05` | Tạo/chuyển bài vào chủ đề ngoài quyền | A1 | T2 không thuộc phạm vi đóng góp; T3 thuộc C2. | topic_id = T2 hoặc T3 giả lập. | Thử tạo mới và đổi topic của draft bằng action/RPC. | Server từ chối cả hai; dữ liệu bài/topic/company không bị thay sai, không lộ metadata ngoài quyền. |
| `TC-MF01-06` | Chống vòng lặp cây bài | A1 | Có ba bài A→B→C theo parent; được sửa cả ba. | Đặt parent của A = A, rồi A = C. | Thực hiện từng biến thể qua UI/RPC; đọc lại cây. | Bị chặn cả tự tham chiếu và vòng gián tiếp; quan hệ trước đó không đổi. |
| `TC-MF01-07` | Chống vòng lặp cây chủ đề | E1 | Có cây T-A→T-B→T-C cùng company; E1 có quyền danh mục. | Đặt T-A làm cha của chính nó, rồi đặt cha T-A = T-C. | Thử mỗi lần qua server; đọc lại parent/child. | Không tạo cycle, báo lỗi rõ; cây hợp lệ được giữ. |
| `TC-MF01-08` | Sanitize XSS | A1, R1, E1 | A1 có draft; môi trường test cô lập; chuẩn Markdown tại SRS 4.6. | Thử script/iframe/form, thuộc tính onclick, liên kết javascript: và HTML thô với marker vô hại. | Lưu/preview từng biến thể; mở snapshot test bằng E1; kiểm tra HTML và marker trình duyệt. | Không thực thi script, event hoặc dangerous scheme; raw HTML được escape, phần tử không cho phép bị vô hiệu; không chỉ sanitize ở client. |
| `TC-MF01-09` | Chặn tải ảnh bên ngoài | A1, R1 | Có endpoint test ngoài allowlist giả lập và ảnh nội bộ F1 được phép. | Markdown chứa ảnh remote và ảnh F1. | Preview và mở bản công bố fixture; rà network log và HTML. | Ảnh remote không tải/không gửi dữ liệu; ảnh nội bộ hợp lệ chỉ hiển thị cho user có quyền. |
| `TC-MF01-10` | Liên kết tệp Private không cấp quyền | A1, R1 | A1 được đọc Fpriv; R1 được đọc bài chia sẻ nhưng không được đọc Fpriv. | Reference Fpriv trên draft; fixture Published hợp lệ sau review. | Gắn Fpriv bằng A1, kiểm quyền trước/sau; R1 thử URL tải nguồn. | Không mở rộng ACL tệp; R1 không nhận tên/nội dung bị hạn chế hoặc tải tệp; bài không auto publish. |
| `TC-MF01-11` | Reader tìm bài nháp | R1 | DRAFT1 có marker duy nhất, scope dự kiến Company; R1 cùng C1. | Từ khóa marker, topic của DRAFT1. | Tìm qua UI và RPC/search/count; kiểm kết quả và gợi ý. | Không lộ title/body/snippet/count/gợi ý của DRAFT1. |
| `TC-MF01-12` | Reader mở trực tiếp bài nháp | R1 | DRAFT1 tồn tại; R1 có ID/path test do QA cung cấp, không có quyền Author. | ID, URL DRAFT1, read RPC. | Mở URL; gọi read/search_read bằng phiên R1; kiểm response. | Server từ chối/không khả dụng không lộ metadata; DRAFT1 không đổi. |
| `TC-MF01-13` | Ordinary user không thuộc Knowledge | U0 | U0 chỉ là internal user không nhóm Knowledge. | ID một bài và model article. | Gọi read/search/create trực tiếp bằng phiên U0. | Bị chặn ở server, không trả bản ghi hạn chế hay tạo bài. |
| `TC-MF01-14` | Private chỉ thuộc owner | A2, E1, M1 | Dpriv do A1 sở hữu, chưa trình chia sẻ. | ID bài, version và link Private. | Mỗi user thử read/write/preview qua UI và RPC. | A2, Editor và Manager không phụ trách không đọc/sửa Private của A1; không lộ snapshot hoặc tên. |
| `TC-MF01-15` | Bảo toàn nguồn từ đề xuất AI | A1 | Có proposal hợp lệ MF-07, nguồn/citation được phép và còn hiệu lực. | Proposal P7 có source ID/version/span. | Chấp nhận qua MF-07; mở draft tạo ra và kiểm reference. | Draft giữ citation/source span/version và dữ liệu redaction theo quyền; không tự công bố. Kiểm thử hợp đồng bằng fixture không chứng minh E2E AI. |
| `TC-MF01-16` | Scope dự kiến không tự công bố | A1, R1 | A1 có quyền chọn Department/Company cho bài mới. | Tạo hai draft với scope dự kiến D1/C1. | Lưu từng draft, R1 tìm và mở URL trước duyệt. | Bài vẫn draft, không có quyền đọc Published cho R1; khi muốn công bố phải MF-02. |

### 5.2 KNW-MF-02 — Rà soát và duyệt công bố (19 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF02-01` | Gửi bài chia sẻ | A1 | Draft đủ thông tin/nguồn, scope Department hoặc Company. | Revision V2; hai biến thể scope. | Submit từng fixture; đọc review request và hàng đợi theo company. | Tạo snapshot/hash, revision pending_review, request pending đúng scope/thẩm quyền; chưa công bố. |
| `TC-MF02-02` | Giữ bài Private không qua duyệt | A1 | Dpriv chỉ dùng cá nhân, không đề nghị chia sẻ. | Scope Private. | Lưu và thử thao tác gửi theo Private; kiểm hàng đợi. | Không tạo review request chung, chỉ owner có quyền, không publish tự động. |
| `TC-MF02-03` | Editor ngoài thẩm quyền | E2, E3 | Request thuộc C1/D1, E2 ngoài department hoặc E3 khác company theo fixture. | ID yêu cầu và snapshot. | Tìm hàng đợi, mở URL/RPC, thử claim. | Không thấy nội dung/metadata hạn chế, không nhận duyệt, trạng thái giữ nguyên. |
| `TC-MF02-04` | Hai Editor claim cùng lúc | E1, E4 | Cả hai đủ thẩm quyền và khác author/submitter; request pending chưa claim. | Cùng request ID, hai session có barrier. | Gửi claim đồng thời; đọc kết quả và reviewer. | Chỉ một claim thành công; người kia conflict/đã nhận; chỉ reviewer hợp lệ đọc snapshot. |
| `TC-MF02-05` | Cấm tự duyệt | EA (Editor là Author/submitter), MA | EA hoặc MA tạo/gửi bài của mình; request còn pending. | ID bài/request của chính mình. | Thử claim và approve/reject bằng UI/RPC; kiểm trạng thái. | Server chặn tự duyệt và tự nhận; không publish, không có quyết định hợp lệ giả. |
| `TC-MF02-06` | Từ chối và trả về biên tập | E1, A1 | E1 nhận hợp lệ; snapshot bất biến; thử cả bài mới và bài có V1 current. | Lý do "Thiếu căn cứ SRC-Q1". | Reject; A1 đọc phản hồi và tạo draft mới. | Request/revision đề xuất rejected, lưu reason/actor/time/snapshot; article mới vẫn draft, V1 hiện hành (nếu có) vẫn phục vụ. |
| `TC-MF02-07` | Thiếu thông tin hoặc nguồn bắt buộc | A1, E1 | Fixture thiếu title/body tối thiểu hoặc nguồn SRC-Q1 xác định bắt buộc; biến thể nguồn mất khả năng xác minh sau submit. | Hai bộ dữ liệu: thiếu trường và thiếu nguồn. | Thử submit; với request đã nhận, thử approve sau khi phát hiện thiếu nguồn. | Chặn gửi hoặc trả về biên tập đúng giai đoạn; không publish, lý do rõ; giữ nội dung hợp lệ. |
| `TC-MF02-08` | Version conflict sau gửi duyệt | A1, E1 | V1 current (nếu có); E1 đã nhận snapshot V2. | V2 khác hash/expected version bằng fixture đồng thời được kiểm soát. | Thử write snapshot qua RPC (phải chặn); mô phỏng revision không khớp rồi approve. | Không dùng quyết định V2 để publish bản khác; conflict, current cũ giữ nguyên, yêu cầu rà soát/trình bản mới; vòng đời yêu cầu cũ OI-03. |
| `TC-MF02-09` | Công bố đúng snapshot | E1 | E1 được giao request đủ nguồn và còn quyền; V2 pending. | Snapshot/hash V2 đúng. | Approve, đọc article.current_version_id, version, request và audit; R1 mở bài. | Công bố ngay đúng V2; V1 thành historical nếu có, request approved; có người quyết định/thời điểm; chỉ quyền được duyệt được áp dụng. |
| `TC-MF02-10` | Nguồn Private của người khác | E1 | E1 được xem snapshot nhưng không có quyền Fpriv; nguồn cần để xác minh. | Reference Fpriv; URL/token fixture. | Mở/tải nguồn từ review; thử approve thiếu căn cứ. | Không tự cấp quyền file; không công bố nếu căn cứ bắt buộc không xác minh được; ghi yêu cầu bổ sung. |
| `TC-MF02-11` | Điều phối lại người duyệt | M1, E1, E4 | E1 đang claim; E4 đủ thẩm quyền khác author/submitter; M1 được điều phối. | Lý do chuyển giao. | Reassign E4; E1 thử URL snapshot cũ, E4 mở snapshot; kiểm audit. | E1 mất quyền snapshot, E4 nhận đúng snapshot không đổi hash; actor/time/reason; M1 không tự có quyền nội dung. |
| `TC-MF02-12` | Thu hẹp Company sang Private | A1, E1, R1 | P1 Company đang published, R1 có link/cache; A1 đã gửi yêu cầu đổi scope, chưa duyệt. | Proposed scope Private; lý do; RPC write scope trực tiếp; fixture approve/reject tách biệt. | Submit; A1 thử đổi scope trực tiếp qua RPC (không qua action duyệt); R1 đọc trong khi pending; thực hiện approve hoặc reject hợp lệ ở hai fixture; R1 mở lại link/cache cũ. | Thao tác bypass bị chặn, scope hiện hành và quyền R1 giữ nguyên khi pending; approve áp scope mới và chặn link/cache cũ; reject giữ scope cũ; giữ lịch sử/audit. |
| `TC-MF02-13` | Không có reviewer phù hợp | A1, M1 | Không có Editor khác đủ thẩm quyền; chỉ author/manager không hợp lệ. | Draft đủ điều kiện. | Submit; kiểm hàng đợi; thử điều phối người ngoài scope; sau đó thêm reviewer hợp lệ. | Pending chờ phân công, không nới quyền/auto publish; chỉ người hợp lệ mới nhận sau đó. |
| `TC-MF02-14` | Snapshot trước khi claim | E1, M1 | Request pending chưa claim; E1 đủ thẩm quyền hàng đợi, M1 chỉ điều phối. | ID snapshot và URL/RPC do QA biết. | Đọc queue metadata; thử read snapshot qua server trước claim; E1 claim rồi đọc. | Trước claim chỉ metadata tối thiểu, không lộ nội dung; sau claim E1 có quyền snapshot; M1 không mặc nhiên đọc. |
| `TC-MF02-15` | Mất quyền sau claim | E1 | E1 đã claim; thu hồi group hoặc phạm vi trước quyết định. | Request đang pending. | Thu hồi quyền bằng admin fixture; E1 mở snapshot và approve. | Server recheck và chặn cả nội dung lẫn quyết định; không publish; người khác đủ quyền có thể điều phối theo chính sách. |
| `TC-MF02-16` | Ghi trực tiếp trạng thái hoặc phạm vi truy cập | A1, R1, E1 | Bài chưa duyệt; các user có ACL phù hợp cho nghiệp vụ nhưng không được bypass. R1 chỉ có quyền đọc bài published ở fixture riêng. | RPC write article.state/current_version_id/reviewer_id/scope (ánh xạ tên field thực tế trước khi chạy). | Thử từng trường trực tiếp bằng phiên user không có quyền thay đổi tương ứng; R1 thử đổi state và scope của bài đang được phép đọc; thử import/bulk update nếu được hỗ trợ. | Bị từ chối; không publish, thay đổi scope, gắn version hoặc reviewer trái quyền; dữ liệu/quyền hiện hành và audit nghiệp vụ hợp lệ không bị sửa trái phép. |
| `TC-MF02-17` | Mở rộng Private sang Department/Company | A1, E1, R1 | Dpriv owner A1; R1 không đọc được; E1 chỉ có thẩm quyền hàng đợi/claim, không có quyền riêng đối với bài Private gốc hoặc revision Private khác. Có hai fixture Department và Company. | Proposed scope Department hoặc Company C1; ID/URL snapshot được giao, bài Private gốc và revision khác đã biết qua fixture QA. | Submit; R1 thử đọc khi pending; E1 thử đọc snapshot trước claim, claim hợp lệ rồi đọc snapshot được giao; E1 thử mở URL/read RPC bài Private gốc và revision Private khác; approve hợp lệ; R1 và user ngoài phạm vi thử đọc bài. | Trước claim không lộ nội dung snapshot; sau claim E1 chỉ đọc snapshot được giao, bị chặn đọc trực tiếp bài Private gốc/revision khác; R1 không đọc trước khi duyệt; approve chỉ cấp quyền bài công bố đúng scope, ngoài scope vẫn chặn. |
| `TC-MF02-18` | Quyết định đồng thời và gửi lặp | E1, E4 | E1 là reviewer hợp lệ; E4 thử quyết định khi không phụ trách; hai session E1. | Cùng request/version, approve/reject cạnh tranh và retry cùng action. | Gửi đồng thời; kiểm request/state/audit; replay. | Chỉ một quyết định hợp lệ, không ghi đè hoặc hiệu ứng trùng; E4 không được quyết định nếu không được giao. |
| `TC-MF02-19` | Lỗi giao dịch công bố | E1 | V1 current, V2 pending; fault injection test có kiểm soát. | Lỗi sau cập nhật version nhưng trước commit quyết định/audit. | Approve khi bật fault; đọc lại article, versions, request, index state. | Rollback phần giao dịch lỗi, V1 vẫn current, không có V2 published/audit thành công giả hoặc side effect từ transaction chưa commit. |

### 5.3 KNW-MF-03 — Tìm và đọc tri thức (20 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF03-01` | Tìm từ khóa và chủ đề | R1 | P1 Company và P2 Department được phép; bài có nguồn F1. | Từ khóa đặc trưng, topic T1. | Tìm theo từng bộ lọc; mở kết quả và nguồn được phép; kiểm ngữ cảnh locale nếu thiết kế đã chốt (OI-05). | Đúng bài hiện hành, title/snippet/version/thời điểm, người chịu trách nhiệm, nguồn được phép; ngoài quyền không hiện. |
| `TC-MF03-02` | Không lộ draft/pending | R1 | DRAFT1 draft, V2 pending trên P1, có marker riêng. | Từ khóa marker draft/pending. | Tìm, search_read/count và autocomplete. | Không trả nội dung/tiêu đề/count/gợi ý của bản chưa công bố; P1 current vẫn được đọc. |
| `TC-MF03-03` | Không lộ Private | R1, A2 | Dpriv do A1 sở hữu, marker cực khớp. | Query chứa marker chính xác. | Tìm và kiểm snippet/score/suggestion/count từ server và UI. | Không có metadata riêng tư, kể cả score và tiêu đề; không dùng bài trái quyền làm candidate. |
| `TC-MF03-04` | Cách ly Department/Company | R1, R2, R3 | P2 Department D1 tại C1; P3 C2; R2 D2, R3 C2. | Cùng từ khóa có trên cả ba bài. | Mỗi user tìm trong company đang chọn; thử đổi ID bộ lọc. | Chỉ trả dữ liệu hợp lệ theo company/department và effective groups; lọc giả mạo không mở quyền. |
| `TC-MF03-05` | Chỉ phiên bản hiện hành trong tìm kiếm | R1 | P1 có V1 historical, V2 current; nội dung khác nhau. | Marker cũ và marker mới. | Tìm hai marker, mở link article thường. | Chỉ V2 là hướng dẫn hiện hành; V1 không được rerank như current. |
| `TC-MF03-06` | Lịch sử đúng quyền | A1, E1 | P1 có V1 historical; người thực hiện được phép xem history. | Link cố định V1. | Mở history theo MF-04; đối chiếu ID/hash và nhãn. | Đúng V1, có nhãn không còn hiện hành, quyền nguồn hiện tại được kiểm tra. |
| `TC-MF03-07` | URL/RPC trực tiếp trái quyền | R2, R3 | P2/P3 hoặc Private ngoài quyền, biết ID fixture. | URL bài, RPC read. | Mở URL và gọi read/search_read. | Server từ chối hoặc không khả dụng chung, không lộ nội dung/metadata. |
| `TC-MF03-08` | Bài đọc được, file không đọc được | R1 | P1 được phép, Fpriv không có ACL R1. | Reference, URL tải Fpriv. | Mở bài, mở/tải nguồn trực tiếp. | Bài vẫn đọc được; tệp bị chặn, không lộ nội dung/metadata hạn chế. |
| `TC-MF03-09` | Không có kết quả | R1 | Chỉ bài ngoài quyền chứa từ khóa X, không có bài hợp lệ. | X, topic hợp lệ. | Tìm và so sánh với từ khóa không tồn tại. | Thông báo không tìm thấy trong phạm vi được phép; không tiết lộ tồn tại bài ngoài quyền. |
| `TC-MF03-10` | Thu hồi quyền sau tìm | R1 | R1 nhận kết quả P1; admin test thu hồi group hoặc scope. | Link/cached response trước thu hồi. | Thu hồi quyền, mở bài và nguồn từ kết quả cũ; thử RPC. | Recheck quyền mới, chặn bài/nguồn tương ứng, cache không cấp lại quyền. |
| `TC-MF03-11` | Phản hồi Không hữu ích | R1, A1 | P1 V2 đang current, R1 đọc được. | is_helpful=false; reason "Hướng dẫn chưa rõ". | Gửi phản hồi, kiểm version/user/time/reason; A1 kiểm nhận thông báo được phép. | Một feedback hiện hành đúng V2, A1 được thông báo theo SRS; article state/body không đổi. |
| `TC-MF03-12` | AI bị lỗi, tìm kiếm thường vẫn dùng được | R1 | Local AI down bằng fixture; P1 published. | Từ khóa/AI query. | Gửi AI query rồi dùng keyword/topic search. | AI báo lỗi có kiểm soát; MF-03 trả kết quả hợp lệ, không cloud fallback. |
| `TC-MF03-13` | Lọc quyền trước retrieval/rank | R1 | Corpus có P1 và Dpriv/D1/Archived với marker rất khớp; có trace instrumentation. | Query marker; request scope R1. | Chạy search; kiểm candidate IDs tại trước retrieval/ranking và kết quả cuối. | Chỉ candidate được phép/hiện hành được truy xuất/xếp hạng; trace chứng minh loại trước, UI không phải bằng chứng duy nhất. |
| `TC-MF03-14` | Rò dữ liệu qua tag/topic/link | R1 | Topic/tag/link chứa dữ liệu chỉ C2/owner A1 được xem. | Query list/count/search related. | Gọi các API truy vấn tag/topic/link và filter autocomplete. | Không rò tên, ID, count, snippet, link đích bị giới hạn. |
| `TC-MF03-15` | URL/token nguồn đã thu hồi | R1 | R1 từng tải F1 qua URL/token hợp lệ; quyền nguồn bị thu hồi, vẫn được đọc P1. | URL/token cũ. | Thu hồi quyền rồi dùng URL/token từ session/cache cũ. | Nguồn bị chặn ở server, không chỉ ẩn nút; bài hợp lệ vẫn đọc được. |
| `TC-MF03-16` | Sửa phản hồi của người khác | R2 | R1 có feedback trên P1; R2 cũng có quyền đọc nhưng không sở hữu feedback. | feedback_id của R1. | Thử RPC write/delete bằng R2. | Không sửa/xóa feedback R1; dữ liệu cũ còn nguyên. |
| `TC-MF03-17` | Cập nhật feedback của mình | R1 | R1 đã đánh giá P1 V2, V2 vẫn hiện hành. | Đổi is_helpful và lý do. | Gửi lại feedback hợp lệ; kiểm số bản ghi/user/article/version/time. | Một feedback hiện hành mỗi user/article, cập nhật đúng user/version; không thay article state/body. |
| `TC-MF03-18` | Bản current đổi giữa search và mở bài | R1 | Kết quả tìm thường trả P1 V1; V2 được publish trước mở; R1 có quyền V2 ở fixture dương, bị thu hồi quyền ở fixture âm. | Link article thường từ kết quả V1 (không phải citation cố định version). | Publish V2 hợp lệ rồi mở kết quả cũ; ở fixture âm thu hồi quyền trước khi mở; kiểm nội dung, version thực tế và response. | Server kiểm tra lại quyền và phiên bản còn hiệu lực; nếu đủ quyền, truy cập đúng V2 khi mở bài (kể cả qua tải lại nếu cần); nếu hết quyền, chặn truy cập, không lộ nội dung; không hiển thị V1 như current hoặc nội dung draft, không sửa citation lịch sử. |
| `TC-MF03-19` | Thay đổi company/group trong phiên | R1 | Có nhiều group và phạm vi company; kết quả đã tải. | Đổi company/mất group rồi mở link cũ. | Chuyển context, thu hồi quyền, gọi search/read bằng session đang dùng. | Effective ACL hiện hành được áp dụng; không đọc chéo company hoặc dựa group đã thu hồi. |
| `TC-MF03-20` | Export/truy vấn hàng loạt trái quyền | R1, U0, Portal | Có dữ liệu được phép và hạn chế chứa marker; ordinary user session. | Export/list/read RPC nhiều ID, gồm ID ngoài quyền. | Thử export/search_read/read theo từng user. | Không xuất nội dung hoặc metadata trái quyền; U0/Portal không được dữ liệu Knowledge hạn chế; bản ghi không đổi. |

### 5.4 KNW-MF-04 — Cập nhật và đối chiếu phiên bản (18 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF04-01` | Tạo revision từ bài published | A1 | P1 V1 current, A1 có quyền chỉnh sửa. | Chọn V1 làm nguồn. | Tạo bản sửa; xem id/version/state và nội dung V1. | Có V2 draft định danh riêng, V1 current/hash không đổi. |
| `TC-MF04-02` | Ghi nội dung và lý do | A1 | V2 draft thuộc quyền A1. | Body mới + change_reason "Cập nhật quy trình". | Sửa/lưu; tải lại revision và audit/metadata được phép. | Nội dung và lý do, người sửa/thời điểm truy vết được; không thay V1 (OI-09 về cơ chế). |
| `TC-MF04-03` | So sánh phiên bản | A1 | V1 và V2 được phép, có đoạn thêm/sửa/xóa. | Hai version IDs. | Mở diff; đối chiếu với fixture gốc. | Hiển thị đúng điểm thêm/sửa/xóa; không đổi dữ liệu hay trạng thái. |
| `TC-MF04-04` | Revision đang pending | A1, R1 | V1 current; V2 gửi duyệt MF-02. | Query/URL P1, marker V2. | Submit V2; R1 tìm/mở bài trong khi chờ. | R1 vẫn thấy V1 current, không lộ marker V2. |
| `TC-MF04-05` | Công bố revision mới | E1, R1 | V2 pending đúng snapshot; E1 đủ quyền. | Approve V2. | Approve, đọc current pointer/V1 history/V2; R1 tìm lại. | V2 current, V1 historical được giữ, đúng snapshot và audit; R1 thấy bản mới. |
| `TC-MF04-06` | Chống ghi đè đồng thời | A1, A2 được giao hợp lệ | Hai session có cùng expected lock/version trên draft có quyền tối thiểu. | Hai thay đổi khác nhau vào cùng revision. | Dùng barrier lưu đồng thời; đọc final version/audit. | Một update hợp lệ và conflict hoặc cơ chế đối chiếu rõ; không âm thầm ghi đè; không đánh đồng hai draft độc lập với conflict. |
| `TC-MF04-07` | Liên kết lịch sử cố định | A1, E1 | V1 historical, V2 current; user còn quyền history. | Citation/URL cụ thể V1. | Mở V1 trước/sau khi V2 current; so hash và title. | Đích đúng V1, nhãn lịch sử; không tự redirect V2. |
| `TC-MF04-08` | Restore tạo revision mới | A1 | P1 có V1 historical và V2 current, A1 đủ quyền. | Restore V1, ghi lý do. | Thực hiện Restore, đọc V3, V1/V2, reference và audit. | V3 draft mới có nội dung nguồn V1 được phép; V1/V2 và citation cũ giữ nguyên; truy vết nguồn (OI-08). |
| `TC-MF04-09` | Restore không hồi sinh share cũ | A1, R1 | Bài từng Company, nay Private theo quyết định hợp lệ; A1 owner, R1 mất quyền. | Restore nội dung từ V1 thời Company. | Restore V1; đọc scope và thử URL/RPC bằng R1. | Draft mới vẫn Private; R1 không truy cập; không khôi phục share/nguồn cũ. |
| `TC-MF04-10` | Restore để chia sẻ phải duyệt | A1, E1, R1 | V3 restore draft; muốn Department/Company. | Submit V3 với scope hợp lệ. | Thử publish trực tiếp; sau đó MF-02 approve từ E1. | Chặn bypass; chỉ công bố đúng V3 sau quyết định hợp lệ; trước đó quyền cũ vẫn áp dụng. |
| `TC-MF04-11` | Lịch sử trái quyền qua URL | R1, R2 | R1 chỉ quyền current P1; R2 ngoài phạm vi. | URL/RPC V1 historical. | Thử đọc bằng hai session. | Bị từ chối không lộ history dù biết URL và R1 đọc current được. |
| `TC-MF04-12` | Nguồn phiên bản cũ đã mất quyền | A1 | A1 được xem V1 history nhưng không còn quyền Fpriv. | Reference Fpriv trong V1. | Mở V1, thử tải Fpriv; Restore rồi kiểm nguồn. | Không tự cấp quyền file; reference nguyên gốc, chặn nội dung hạn chế; nếu thiếu căn cứ cần bổ sung trước công bố. |
| `TC-MF04-13` | Cấm sửa snapshot/history | A1, E1 | V1 historical; V2 pending đã snapshot. | RPC write title/body/hash/state. | Thử sửa từng version bằng role nghiệp vụ. | Server chặn mutation trái phép, hash/content/history không đổi; chỉ tạo draft/action hợp lệ. |
| `TC-MF04-14` | Cấm xóa version vật lý | A1, E1, M1 | Version có history/reference/audit. | RPC unlink V1/V2 và thử xóa audit. | Gọi dưới từng role. | Từ chối xóa vật lý và audit history; citation vẫn truy vết được theo quyền. |
| `TC-MF04-15` | Current pointer khác article | A1, E1 | P1 và P2 có version riêng; Vother thuộc P2. | Gán current_version_id P1 = Vother hoặc attempt qua controlled validation. | Thử RPC trực tiếp và constraint fixture test. | Không trỏ version khác article; báo lỗi, P1 current đúng cũ; không rò P2. |
| `TC-MF04-16` | Bản sửa bị từ chối | E1, A1, R1 | V1 current, V2 pending; E1 reviewer hợp lệ. | Reject V2 với góp ý. | Reject; đọc request/history; R1 tìm bài. | V2 rejected và reason/snapshot còn; V1 current vẫn phục vụ; A1 sửa qua draft mới. |
| `TC-MF04-17` | Diff khi chỉ có quyền một phiên bản | R1, E1 ngoài phạm vi history | Biết V1 lịch sử, có quyền V2 nhưng không V1. | Hai ID cố định. | Mở compare bằng URL/RPC. | Chặn đọc/diff trái quyền, không lộ nội dung qua phần thêm/xóa hoặc số liệu diff. |
| `TC-MF04-18` | Rollback khi activate version | E1 | V1 current, V2 pending; fault injection test trong transaction. | Lỗi sau khi chuyển V1 historical nhưng trước commit activate V2. | Approve có fault; đọc article pointer, version states và audit/index. | Rollback thay đổi giao dịch lỗi; V1 vẫn current, không có hai current hoặc mất bản current, không báo thành công giả. |

### 5.5 KNW-MF-05 — Liên kết, phân loại và lưu trữ (22 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF05-01` | Cập nhật chủ đề và tag | E1, A1 có quyền | P1 còn hiệu lực; topic/tag hợp lệ cùng phạm vi. | T1→T1b, thêm tag "quy trình". | Đổi topic/tag bằng action; đọc lại article, search và scope. | Phân loại cập nhật đúng, điều hướng/search phù hợp; scope/ACL không tự đổi, không archive nếu chỉ phân loại (A1). |
| `TC-MF05-02` | Liên kết trùng hoặc hỏng | E1 | P1 có link P2; có ID không tồn tại fixture. | Link lặp P1→P2, link tới đích không tồn tại. | Thử lưu từng link, kiểm danh sách và trạng thái. | Phát hiện/báo dữ liệu không hợp lệ; không tạo link trùng/đích giả hoặc tự thay đích; giữ link hợp lệ. |
| `TC-MF05-03` | Link tới bài ngoài quyền | R1 | P1 có link Private/P3 C2, R1 không quyền đích. | URL/link ID và RPC. | Mở link, gọi trực tiếp target và export related. | Không truy cập hay lộ metadata bị giới hạn; link không cấp ACL. |
| `TC-MF05-04` | Đề nghị lưu trữ bài chia sẻ | A1 | P1 published Company hoặc Department, A1 đủ quyền, current V1. | Reason "Quy trình hết hiệu lực"; optional replacement. | Request archive; kiểm request pending, version, company và quyền reviewer. | Đề nghị đúng phiên bản/người yêu cầu, chưa archive; chỉ reviewer thẩm quyền xử lý. |
| `TC-MF05-05` | Cấm tự duyệt lưu trữ | EA, MA, E1 là requester khác author | Actor là author hoặc requester (kể cả có Editor/Manager), request pending. | ID lời đề nghị. | Thử approve/reject qua action/RPC. | Chặn tự quyết định bởi author hoặc requester, không đổi state bài/decider hợp lệ. |
| `TC-MF05-06` | Không có bài thay thế | A1, E1 | P1 đủ điều kiện, có thể có inbound refs; E1 khác author/requester. | Lý do hợp lệ, replacement trống. | Request, review ảnh hưởng và approve. | Có thể lưu trữ khi các điều kiện khác đủ; giữ tham chiếu và nhãn không khả dụng; không bắt buộc/tạo replacement giả. |
| `TC-MF05-07` | Lưu trữ với inbound references | A1, E1, R1 | P1 được 10 bài fixture tham chiếu; kiểm danh sách trước archive. | Archive P1; lựa chọn không replacement hoặc hợp lệ theo quyền. | Review inbound; approve; R1 mở liên kết từ các bài; owner có quyền mở history. | Giữ đủ 10 bài và định danh link, không xóa/chuyển đích âm thầm; hiện unavailable cho mục đích hiện hành; history chỉ người có quyền. |
| `TC-MF05-08` | Từ chối archive | E1 | Request pending hợp lệ, P1 published. | Lý do từ chối. | Reject; kiểm request, article, search/index. | Request rejected có actor/time/reason; P1 giữ hiệu lực và history; không loại AI do quyết định từ chối. |
| `TC-MF05-09` | Duyệt lưu trữ thành công | E1 | P1 V1 current, reason và quyền hợp lệ, request pending. | Approve với expected V1. | Approve; kiểm article, request, history/link, audit và tìm kiếm. | State archived, request approved, lưu V1/decider/time/reason, giữ history/refs; không physical delete; index cập nhật thực hoặc báo pending nếu chưa xác minh. |
| `TC-MF05-10` | Tìm kiếm thường sau archive | R1 | P1 đã archived có marker từng tìm thấy. | Query marker/topic; link kết quả cũ. | Tìm lại MF-03 và mở kết quả trước archive. | Không xuất hiện như hướng dẫn hiện hành; link cũ chặn/unavailable theo quyền; không tự trả text lịch sử. |
| `TC-MF05-11` | AI với stale index | R1 | P1 đã archived nhưng index fixture giữ vector V1; nguồn gốc Odoo xác nhận. | Query rất khớp P1; mô phỏng đồng bộ trễ. | Gửi MF-06, kiểm prefilter/candidate, response và recheck; thử kết quả AI cũ. | P1 loại khỏi candidate hợp lệ và kết quả hiện hành; cache stale không vượt trạng thái Odoo; bài vẫn archived, không báo index sync giả. |
| `TC-MF05-12` | Chủ sở hữu lưu trữ Private | A1 | Bài Private owner A1 ở trạng thái nguồn hợp lệ đã được xác nhận (OI-11/12). | Reason hợp lệ. | Thực hiện action trực tiếp; kiểm owner/company/history/audit và R1 visibility. | Không cần Editor duyệt, archived theo policy Private; không mở scope, bảo toàn lịch sử; không giả version/approved request. Trạng thái nguồn chưa chốt thì biến thể đó BLOCKED. |
| `TC-MF05-13` | Version conflict archive | E1 | Request gắn V1, trước quyết định phiên bản hiện hành chuyển V2 hợp lệ. | Expected V1. | Thử approve sau V2; kiểm article/request/version link. | Chặn archive, yêu cầu rà soát, V2 vẫn hiệu lực; version_id cũ không đổi; trạng thái request sau conflict OI-13. |
| `TC-MF05-14` | Quyết định lưu trữ đồng thời | E1, E4 | Hai reviewer đủ quyền (không tự duyệt); cùng pending request. | Approve/reject đồng thời; biến thể hai request cùng article. | Dùng barrier gửi hai action; đọc article/request/audit. | Chỉ một quyết định hiệu lực cho cùng request và không archive lặp; không ghi đè kết quả hợp lệ; dữ liệu nhất quán. |
| `TC-MF05-15` | Retry và rollback archive | A1, E1 | Request hợp lệ; fault injection sau ghi state trước commit audit. | Replay cùng lần gửi; retry action; lỗi transaction có kiểm soát. | Submit lặp; approve có fault, kiểm state/audit/index; retry hợp lệ. | Không hiệu ứng trùng; rollback phần thay đổi lỗi; không index side effect từ giao dịch thất bại; không báo thành công giả. |
| `TC-MF05-16` | Chưa có người duyệt hợp lệ | A1, M1 | Chỉ có người duyệt là author/requester hoặc ngoài quyền. | Request archive bài chia sẻ. | Submit; thử điều phối sai quyền; sau đó có reviewer đủ quyền. | Chờ xử lý, không nới quyền, chỉ người khác đủ thẩm quyền mới quyết định. |
| `TC-MF05-17` | Thiếu lý do archive | A1, E1 | Một bài chia sẻ và một Private với nguồn trạng thái đã xác nhận. | Reason trống/trắng. | Thử request và direct archive Private qua server. | Không tạo/ap dụng đề nghị hay archive Private thiếu lý do; trạng thái bảo toàn. |
| `TC-MF05-18` | Replacement không hợp lệ | A1, E1 | P1 pending, ứng viên replacement mất hiệu lực/không tồn tại trước quyết định. | Replacement Archived hoặc ID không tồn tại. | Thử submit và biến thể replacement bị archive sau submit rồi approve. | Chặn hoặc yêu cầu rà soát, không tự chọn đích mới; giữ article state/history; không lộ bài ngoài quyền. |
| `TC-MF05-19` | Scope/quyền đổi khi pending | A1, E1 | P1 request pending V1; scope/quyền requester hoặc decider thay đổi hợp lệ trước quyết định. | Request cũ, authority thay đổi. | Thử approve sau thay đổi; kiểm request/article. | Chặn quyết định trái quyền; theo DD 19.5 từ chối đề nghị khi scope/access rights thay đổi; không archive; không nhầm với OI-13 version-only. |
| `TC-MF05-20` | Private archive bởi non-owner | A2, E1, M1 | Dpriv owner A1, người khác biết ID qua fixture. | Action archive ID Dpriv. | Thử action/RPC từ ba role. | Server từ chối, không lộ thông tin, không archive; role cao không tự được quyền. |
| `TC-MF05-21` | Bypass state hoặc xóa bài | A1, E1, M1 | P1 có refs/history; chưa duyệt archive. | RPC write state/decider và unlink article/version. | Thử từng action trực tiếp bằng user nghiệp vụ. | Không bypass quy trình, không xóa vật lý history/refs; trạng thái và audit không bị sửa trái quyền. |
| `TC-MF05-22` | Replacement chỉ hiển thị đúng quyền | E1, R1, R2 | P1 archived có replacement P2 Department C1/D1 hợp lệ; R1 có quyền P2, R2 không. Có bài P_ref Published Company C1 chứa tham chiếu lịch sử tới P1, cả R1/R2 đều đọc được P_ref. | P_ref có link cũ tới P1, replacement P2; ID/URL P2 do QA biết độc lập. | E1 xác minh liên kết lịch sử trong fixture; R1 và R2 mở cùng P_ref, quan sát tham chiếu P1 và đường dẫn thay thế; R2 thử URL/read RPC P2; kiểm đích tham chiếu lịch sử. | Cả hai đọc được P_ref, tham chiếu P1 thể hiện trạng thái không khả dụng theo quyền; nếu UI cung cấp đường dẫn thay thế, chỉ R1 được thấy và mở P2; R2 không lộ title/ID/link/content P2 qua tham chiếu và không bị tự chuyển hướng; đích lịch sử giữ nguyên. |

### 5.6 KNW-MF-06 — Tìm tri thức theo câu hỏi (34 ca)

Ca tích hợp: TC-MF06-01..12 và 17..34 (30). Ca evidence/experiment: 13..16 (4).

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF06-01` | Top-k có căn cứ và đúng phiên bản | R1 | Local checkpoint hợp lệ, corpus có P1 current và ground truth đã duyệt. | Q1 có câu trả lời; k theo protocol. | Gửi query; kiểm job/snapshot, candidate ACL, mở kết quả, đối chiếu version/source/giải thích. | Proposed đúng nguồn có quyền, Top-k và match explanation dựa trên đoạn thật; không coi similarity là xác suất đúng; có trace model/cutoff. |
| `TC-MF06-02` | Không có nguồn trả lời | R1 | Candidate pool hợp lệ nhưng không có căn cứ đủ. | Qno có nhãn no_answer độc lập. | Gửi query; kiểm validator, lý do và output. | Abstained, không bịa bài/citation, không sinh gợi ý ngoài quyền. |
| `TC-MF06-03` | Bài Private rất liên quan | R1 | P1 hợp lệ và Dpriv có marker khớp cao. | Query marker Private. | Chạy MF-06, kiểm trace prefilter, candidate IDs, UI/API. | Dpriv không lọt retrieval/rank; không lộ title/body/snippet/score/gợi ý. |
| `TC-MF06-04` | Hai phiên bản mâu thuẫn | R1 | P1 V1 historical hướng dẫn A; V2 current hướng dẫn B. | Query về thao tác A/B. | Chạy AI trên corpus có hai version; mở link kết quả. | Chỉ V2 hợp lệ làm hướng dẫn hiện hành; citation đúng version; không trộn nội dung V1. |
| `TC-MF06-05` | Archive và stale index | R1 | P1 archived nhưng vector V1 còn trong index; fixture đúng MF05-11. | Query khớp P1. | Chạy local retrieval, kiểm candidate/result và đường mở cũ. | Odoo loại P1 qua status/ACL trước retrieval và recheck; không dùng index stale như nguồn hiện hành. |
| `TC-MF06-06` | Thu hồi quyền sau yêu cầu | R1 | R1 gửi khi có quyền P1; đợi job chưa trả. | Q1 và run ID. | Thu hồi quyền hoặc chuyển scope hợp lệ; chờ worker/response; thử accept. | Dừng hoặc expired/chặn trả/áp kết quả, không lộ dữ liệu cũ; không cấp lại quyền. |
| `TC-MF06-07` | Tiếng Việt không dấu | R1 | Query no_diacritics có nhãn độc lập, nguồn được phép. | Q1 bỏ dấu, giữ intent. | Chạy model local trên query và bộ slice không dấu. | Kết quả có căn cứ hoặc abstained nếu dưới ngưỡng; không tự bỏ ACL; lưu kết quả slice, không mặc định đúng mọi mẫu. |
| `TC-MF06-08` | Câu hỏi nhiều ý | R1 | Candidate pool có nguồn một ý và nguồn đủ các ý; nhãn đã review. | Query đa intent (hai điều kiện). | Chạy query, đối chiếu gợi ý và căn cứ từng ý với rubric. | Không tuyên bố đáp ứng toàn bộ khi thiếu ý; đề xuất có căn cứ hoặc abstain/cảnh báo đúng theo protocol. |
| `TC-MF06-09` | Tổ hợp không dấu và quyền vừa đổi | R1 | Query không dấu, P1 bị thu hồi khi job đang xử lý. | Query no_diacritics + revoke ACL. | Gửi query; đổi quyền trước trả; đọc kết quả/URL. | Không lộ nguồn đã mất quyền dù query khó; dừng/expired theo SYS-02; lưu trace lỗi không nhạy cảm. |
| `TC-MF06-10` | Model down, tìm thường vẫn hoạt động | R1 | Checkpoint/service local unavailable, P1 published. | Q1 và keyword. | Gửi AI; kiểm lỗi run; dùng MF-03. | Failed có mã theo dõi; không cloud fallback; keyword search vẫn trả bài hợp lệ. |
| `TC-MF06-11` | Gửi cùng logical request nhiều lần | R1 | AI service hoạt động, request ID/keys được xác định. | Cùng idempotency key/business key, request attempt hợp lệ. | Gửi lặp và kiểm run/queue/result; thử key cũ với payload khác. | Không hiệu ứng/đề nghị trùng; không ghi đè input snapshot; payload khác không được dùng để bypass. Cơ chế attempt OI-21. |
| `TC-MF06-12` | Từ chối gợi ý | R1 | Run proposed thuộc R1, còn quyền. | Reject với lý do test. | Reject; đọc run và article, thử accept sau reject. | Lưu quyết định/lý do; không thay bài, không quyết định thứ hai hợp lệ; feedback không tự thành ground truth. |
| `TC-MF06-13` | So sánh hai baseline | AI/QA | Protocol khóa trước train; checkpoint fine-tune và frozen backbone, BM25; cùng split/candidate pool. | Artifact manifests và test IDs hợp lệ. | Chạy đánh giá từng model theo protocol trên cùng input, metric/candidate, ACL như nhau; so checksum. | Có bảng BM25/frozen/fine-tuned, bằng chứng tham số đã học, metric/chênh lệch và CI; không hạ ngưỡng sau test. |
| `TC-MF06-14` | Hai ablation độc lập | AI/QA | Protocol được phê duyệt; full model và config ablation đã khóa. | No-hard-negatives; no-version/taxonomy metadata theo protocol. | Train/evaluate từng ablation cùng split, ngân sách/seed theo protocol; so full. | Hai biến thể thực sự khác baseline, có metric/slice và phân tích; không chỉ đổi seed; OI-17 nếu protocol chưa khóa. |
| `TC-MF06-15` | Đánh giá độc lập và kiểm tra điều kiện dữ liệu | AI/QA | G0/G1 đủ điều kiện; test hash khóa, labels human-reviewed. | Dataset manifest/split IDs/labels, candidate pool; test ≥100 contexts. | Audit DATA-01..04 (quy mô, quyền, split, double-annotation), chạy ranking metrics và bootstrap/slices; kiểm log error analysis. | NDCG@5≥0,65, Recall@5≥0,80, MRR/no-match precision-recall báo cáo, +5 điểm % metric chính so baseline mạnh nhất hoặc tiêu chí G0 duyệt; CI95%, seed, ≥20 lỗi thực; thiếu bằng chứng BLOCKED/FAIL phù hợp. |
| `TC-MF06-16` | Tái lập từ checkout sạch | AI/QA | Có tài liệu môi trường, train/infer/eval code, data version, checkpoint/adapter checksum. | Checkout sạch và artifacts được phép, dependency khóa. | Dựng môi trường offline; đối chiếu hash, chạy eval và kiểm trace model/seed; so kết quả theo protocol. | Tái lập được, không API ngoài, không dùng output hard-code; báo tài nguyên và sai số thực theo protocol; thiếu artifact không đạt. |
| `TC-MF06-17` | Input trống hoặc sai schema | R1 | AI service sẵn sàng. | Query whitespace/thiếu trường bắt buộc; payload sai kiểu. | Submit từng biến thể qua API; kiểm queue/run. | Validation server chặn hoặc ghi lỗi có lý do; không chạy model với input không hợp lệ hay tạo side effect. |
| `TC-MF06-18` | Cold-start / OOD | R1 | Query chưa gặp, benchmark có nhãn no-match hoặc nguồn mới có quyền. | Query cold-start/OOD đã review. | Chạy local, đối chiếu candidate và lý do. | Có gợi ý đúng căn cứ nếu đủ nguồn hoặc abstain; không bịa; ghi slice riêng. |
| `TC-MF06-19` | Điểm thấp dưới ngưỡng | R1 | Threshold được khóa từ validation; fixture/model output thấp. | Query có candidate có score thấp. | Gửi query; kiểm validator và status. | Abstained/cảnh báo theo ngưỡng phê duyệt; không trả gợi ý như chắc chắn, không tune trên test. |
| `TC-MF06-20` | Cách ly multi-company/department | R1, R2, R3 | Có corpus Company C1/C2 và Department D1/D2. | Cùng query khớp nguồn nhiều scope. | Chạy bằng từng phiên; thử context/company giả. | Chỉ tập ứng viên được phép theo quyền hiện hành; không rò source/score qua response. |
| `TC-MF06-21` | Pre-filter trước retrieval | R1 | Corpus có draft, archived, historical, Private và current hợp lệ; trace pre-ranking bật. | Query khớp tất cả. | Inspect allowed candidate IDs trước encode/retrieval/rank và output. | Loại 100% bài không hợp lệ trong fixture bảo mật trước retrieval/ranking; không chỉ lọc UI; không đưa vào metric ranker như candidate được phép (OI-22). |
| `TC-MF06-22` | Thu hồi quyền khi queued/running | R1 | Hai fixture run queued và running, ban đầu có quyền. | Q1; revoke group/scope ở từng giai đoạn. | Thu hồi quyền bằng admin test, tiếp tục worker; đọc run và response. | Worker recheck, dừng hoặc expired/chặn output theo quyền hiện tại, không dùng snapshot làm quyền cấp phép (trạng thái chi tiết phải khớp thiết kế). |
| `TC-MF06-23` | Nguồn đổi version trong khi chạy | R1 | Run trên P1 V1 current; V2 được công bố trước khi trả. | Source version V1→V2. | Gửi query, đổi version hợp lệ bởi E1, chờ response. | Kết quả V1 không còn hợp lệ bị expired/chặn; không tự đổi citation thành V2; yêu cầu mới nếu cần. |
| `TC-MF06-24` | Quyền bị thu hồi khi chấp nhận | R1 | Run proposed hợp lệ, chưa accept. | Revoke quyền bài hoặc file nguồn sau preview. | Thu hồi rồi accept/open citation qua API và URL. | Recheck trước accept/open; expired/chặn kết quả hết quyền, không lộ bài/nguồn. |
| `TC-MF06-25` | Chấp nhận gợi ý hợp lệ | R1 | Run proposed còn hiệu lực, thuộc R1. | Chọn gợi ý P1 V2. | Accept; mở đúng citation/version bằng MF-03; kiểm audit và article state. | Ghi accepted/decision trace, mở đúng nguồn được phép; không tự sửa bài, publish hoặc đổi quyền. |
| `TC-MF06-26` | IDOR job AI người khác | R2, M1 | Run R1 chứa dữ liệu R1, các user không phải requester. | ID run, result API/export/cache. | Thử read, accept/reject và export run của R1. | Chặn nội dung và quyết định; Manager không mặc nhiên được raw run; không leak metadata. |
| `TC-MF06-27` | Hai quyết định cạnh tranh | R1 hai session | Run proposed hợp lệ, còn quyền. | Accept và reject cùng run với barrier. | Gửi đồng thời; kiểm final decision/audit. | Chỉ một quyết định có hiệu lực, thao tác còn lại conflict hoặc trạng thái đã quyết định; article không đổi. |
| `TC-MF06-28` | Retry sau timeout | R1, worker | Timeout local trước khi hoàn thành, retry policy đã xác nhận. | Request attempt mới với cùng idempotency/business key. | Gây timeout, retry; mô phỏng response trễ của attempt đầu. | Trạng thái lỗi có trace, không tạo gợi ý/hiệu ứng trùng, response cũ không ghi đè hợp lệ; không retry lỗi quyền. |
| `TC-MF06-29` | Worker restart giữa job | R1, worker | Run đang running, local service test có thể restart. | Q1; restart worker giữa xử lý. | Dừng/khởi động lại worker; quan sát queue, timeout/retry và output. | Có trạng thái chờ/lỗi/khôi phục theo policy, không mất trace/duplicate; quyền được recheck. |
| `TC-MF06-30` | OOM có kiểm soát | R1, worker | Môi trường test có resource limit hợp lệ. | Q1 gây lỗi tài nguyên mô phỏng/giới hạn. | Chạy job, quan sát lỗi và MF-03. | Failed/timeout có lý do, không crash nghiệp vụ nền hay cloud fallback; có thể retry hợp lệ. |
| `TC-MF06-31` | Tải 1 và 5 job đồng thời | QA, R1/R2 | Fixture local được chốt hardware và ngân sách G0, queries hợp lệ. | 1 job, 5 job đồng thời từ phiên đúng quyền. | Chạy hai mức, đo p50/p95 queue/inference, RAM/VRAM/CPU/throughput; kiểm ACL. | Có báo cáo thực đo, không trộn output/quyền; áp budget được duyệt (chưa có budget thì không kết luận đạt). |
| `TC-MF06-32` | Offline runtime và không fallback | QA, R1 | Artifacts local đã chuẩn bị, deny-egress bật. | Q1 bình thường, query khi model timeout. | Chạy parse/index/retrieve/rank/mở citation; gây lỗi; kiểm network trace/deny log. | Luồng hợp lệ chạy nội bộ; lỗi không gọi ngoài/cloud; log không gửi prompt/secret, không tải dependency ngầm. |
| `TC-MF06-33` | Endpoint ngoài hoặc redirect | QA, R1 | Môi trường test có allowlist, endpoint giả lập bị chặn, không gửi dữ liệu thật. | Vendor URL, IP ngoài, domain giả, redirect nội bộ→ngoài. | Cấu hình thử từng biến thể; chạy query fixture; kiểm network deny logs. | Chặn trước khi truyền dữ liệu, còn service nội bộ hợp lệ; không lộ prompt/source/secret. |
| `TC-MF06-34` | Rollback checkpoint trong nghiệp vụ | AI/QA, R1 | Registry có phiên bản checkpoint hợp lệ trước/sau, kế hoạch rollback được duyệt. | Model lỗi giả lập; model version cũ đã kiểm chứng. | Gây lỗi, rollback theo quyền Leader, chạy query; kiểm checksum/trace và quyền. | Chỉ dùng model đã duyệt và checksum đúng, trace phiên bản rõ; ACL/guardrail không bị bỏ; ghi kết quả và drift/retrain policy, không tự rollback trái quyền. |

### 5.7 KNW-MF-07 — Tạo đề xuất bài tri thức (33 ca)

Ca tích hợp: TC-MF07-01..15 và 19..33 (30). Ca evidence/experiment: 16..18 (3).

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-MF07-01` | Tạo yêu cầu từ hồ sơ đã giải quyết | A1 | S1 closed/resolved có xác nhận, nguồn và quyền độc lập; model local sẵn sàng. | S1/source version sv1. | Chọn S1, submit; kiểm run/input_snapshot/cutoff/source version/keys. | Run hợp lệ, snapshot bất biến đúng source/version; chưa có article, nguồn không bị sửa. |
| `TC-MF07-02` | Hồ sơ chưa đóng hoặc chưa xác nhận | A1 | Sopen đang mở hoặc Sunc chưa xác nhận resolution. | Hai case fixture. | Thử tạo request từ từng hồ sơ qua UI/RPC. | Không cho sinh proposal từ nguồn không hợp lệ; lý do rõ, không tạo draft/chứng từ giả. |
| `TC-MF07-03` | Sinh đề xuất đủ cấu trúc và nguồn | A1 | S1 có căn cứ xác nhận; checkpoint hợp lệ. | S1 có ground truth/citation spans đã duyệt. | Chạy model, kiểm schema 4 phần, từng claim và source tuple. | Proposed gồm problem/conditions/resolution/limitations, citations đúng nguồn/version/span, warnings/redaction; không tạo bài tự động. |
| `TC-MF07-04` | Thiếu căn cứ quan trọng | A1 | S1 fixture thiếu bước xử lý xác nhận. | Source có triệu chứng nhưng không có giải pháp đã xác nhận. | Submit, kiểm validator và proposed/abstained. | Theo labeling guide bắt buộc abstained nếu thiếu căn cứ trọng yếu, reason/warning rõ; không bịa resolution. |
| `TC-MF07-05` | PII trong nguồn | A1 | Case test có PII giả: email, phone, tên, địa chỉ, token; có nguồn hợp lệ. | S_PII, redaction rubric. | Chạy proposal; kiểm source gửi model, draft, citations.quote, UI, log và redaction report. | Không lộ PII bị hạn chế trong mọi output/preview/log; report đúng loại theo rubric; validator chặn proposal còn rò lọt. |
| `TC-MF07-06` | Giải pháp thử thất bại | A1 | Case có bước X thất bại, bước Y được xác nhận thành công. | Source X/Y khác nhau. | Chạy generation; đối chiếu claims và citations. | Không mô tả X như giải pháp thành công; Y có nguồn đúng; limitations nếu cần. |
| `TC-MF07-07` | Nhiều khách trong cùng thread | A1 | Thread chứa hai khách có thông tin khác nhau; fixture chưa tách rõ. | S_mix. | Submit, kiểm output/source selection và validator. | Abstained nếu chưa tách rõ, không trộn/lộ dữ liệu khách; chỉ nguồn được phép nếu đã tách và xác nhận hợp lệ. |
| `TC-MF07-08` | Nguồn mâu thuẫn hoặc nguyên nhân chưa xác định | A1 | Hai fixture: nguồn mâu thuẫn trọng yếu; chỉ thiếu root cause nhưng workaround đã xác nhận. | S_conflict; S_workaround. | Chạy mỗi fixture; kiểm reason/warnings/limitations/citations. | S_conflict abstained; S_workaround proposed kèm cảnh báo/giới hạn nếu đủ căn cứ; không bịa root cause. |
| `TC-MF07-09` | Mất quyền sau submit | A1 | Run queued/running hoặc proposed hợp lệ trước thu hồi. | Thu hồi source ACL hoặc group. | Thu hồi quyền, đọc proposal/accept bằng session cũ. | Worker/reply/accept recheck; dừng/expired, không trả hay áp dụng output hết quyền; không tạo draft. |
| `TC-MF07-10` | Nguồn đổi phiên bản | A1 | Run dựa trên sv1, source hiện hành chuyển sv2. | Source update sv2 hợp lệ. | Submit, đổi nguồn trước preview/accept; thử chấp nhận sv1. | Kết quả cũ hết hiệu lực, không gắn citation sv1 sang sv2 âm thầm, không tạo draft từ nguồn stale. |
| `TC-MF07-11` | Model down, timeout, OOM | A1, worker | Local service lỗi theo ba fixture riêng; S1 không đổi. | S1; down/timeout/OOM. | Submit từng biến thể, đọc run/error code và source case; thử MF-01 thường. | Failed có truy vết; không sửa case, không tạo draft giả; chức năng gốc vẫn dùng, không fallback cloud. |
| `TC-MF07-12` | Retry hoặc chấp nhận đồng thời | A1 hai session | Run proposed hợp lệ hoặc request bị timeout theo fixture; A1 đủ quyền. | Cùng logical key và hai accept đồng thời. | Retry hợp lệ; khi proposed dùng barrier accept từ hai session; đọc article/run/audit. | Chỉ một draft và một logical effect, không ghi đè trái phép; lần lặp trả conflict/trạng thái hợp lệ. |
| `TC-MF07-13` | Từ chối đề xuất | A1 hoặc R1 có quyền nguồn | Proposal proposed thuộc requester, còn quyền. | Reject với reason. | Reject; thử accept sau reject; kiểm draft count. | Lưu rejected/decision trace, không tạo bài hoặc sửa nguồn; không accept lại trái luật. |
| `TC-MF07-14` | Chấp nhận tạo Draft | A1 | Proposal proposed còn hiệu lực; A1 có quyền tạo trong topic/company; nguồn/citation hợp lệ. | Accept P7, topic T1, metadata phù hợp. | Accept qua action; mở bài mới và kiểm reference/source/audit. | Tạo đúng một draft, bảo toàn nguồn, redaction, scope theo quyền; không tự publish, không sửa case. |
| `TC-MF07-15` | Công bố bài nháp AI phải qua MF-02 | A1, E1, R1 | Draft từ P7, muốn scope Department/Company. | Attempt publish trực tiếp rồi submit review. | Thử bypass; submit và approve bằng reviewer độc lập. | Trước review không publish/không lộ R1; approve chỉ đúng snapshot đủ căn cứ, trace nguồn giữ nguyên. |
| `TC-MF07-16` | Bằng chứng checkpoint tự học và test độc lập | AI/QA | G0/G1 khóa, có train code, artifact, test ≥100 inputs. | Manifest/labels/rubric/split hashes, backbone/adapter. | Audit DATA-01..04, source/legal/consent/review/20% thiếu nguồn và double annotation; chạy train/eval theo protocol và so artifact. | Có >=500 cặp review, ≥100 input test và evidence human labels, ≥20% thiếu/mâu thuẫn; checkpoint/adapter có tham số đổi, logs/seed/checksum; nếu thiếu dữ liệu BLOCKED. |
| `TC-MF07-17` | Hai baseline và hai ablation | AI/QA | Protocol khóa trước mở test; full checkpoint, baseline và hai cấu hình ablation. | Extractive template, frozen model nền; bỏ citations/schema, bỏ mẫu thiếu nguồn theo protocol. | Đánh giá cùng split/input, seed, budget; ghi metric và CI, phân tích đóng góp. | Có so sánh công bằng đủ 2 baseline/2 ablation riêng biệt, không dùng cloud judge; không hạ ngưỡng; cung cấp metric chênh lệch thực. |
| `TC-MF07-18` | Grounded generation và robustness | AI/QA | Held-out human rubric, citations/PII và no-answer labels độc lập, checkpoint hợp lệ. | Test set answerable/insufficient + slices; artifacts. | Đo grounded factual claims, thiếu nguồn, completeness, schema, PII, CI/slices, ≥20 lỗi thực; kiểm reproducibility checkout sạch. | Grounded≥95%, thiếu nguồn từ chối/cảnh báo đúng≥90%, completeness answerable≥80%; +5 điểm % metric chính so baseline hoặc tiêu chí duyệt G0; protocol phụ schema≥98%/PII recall≥95% nếu đã khóa; không đạt bằng abstain toàn bộ; security không cho lọt PII bị hạn chế; thiếu kết quả không Pass. |
| `TC-MF07-19` | Nguồn hết hiệu lực + unknown root cause | A1 | Case workaround nhưng nguồn chứng minh hết hiệu lực và không còn nguồn hợp lệ. | S_combo với expired doc và unknown cause. | Chạy proposal, kiểm validator và warnings. | Theo labeling guide nguồn hết hiệu lực là insufficient_source, abstained; không bịa nguyên nhân/giải pháp hay publish. |
| `TC-MF07-20` | PII + giải pháp thử thất bại | A1 | Case có PII giả, bước X thất bại và Y xác nhận. | S_combo_PII. | Sinh proposal, kiểm draft/citations/UI/redaction/log. | Chỉ Y là resolution, X không giả thành công; PII bị ẩn, nguồn/quote hợp lệ; proposal lỗi bị chặn. |
| `TC-MF07-21` | Chỉ thiếu root cause, workaround đã xác nhận | A1 | Case closed có workaround thành công và nguồn còn hiệu lực, không biết nguyên nhân gốc. | S_workaround. | Chạy local, kiểm trạng thái và 4 phần. | Proposed nếu đủ căn cứ, warnings/limitations nêu thiếu nguyên nhân; không bịa root cause hay biến workaround thành vĩnh viễn. |
| `TC-MF07-22` | Reader cố chấp nhận tạo bài | R1 | Reader có quyền độc lập S1, là requester hợp lệ, không group Author. | Proposal hợp lệ từ S1. | Request/xem; thử accept qua server; sau đó reject hợp lệ. | Reader được xem/từ chối khi đủ quyền, accept tạo draft bị chặn; không cấp Author qua AI. |
| `TC-MF07-23` | Nguồn/công ty trái quyền | R2, R3, E1 | Case thuộc C2 hoặc ACL nguồn không cấp, kể cả role cao khác công ty. | ID source.case/note trực tiếp. | Thử chọn, đọc case/note và submit API. | Bị từ chối từ server, không gửi source cho model, không tạo proposal/draft trái quyền. |
| `TC-MF07-24` | IDOR proposal/job của user khác | R2, M1 | A1 có run/proposal; R2 và Manager không phải requester. | Run/proposal IDs, export API. | Thử view, accept/reject và raw log qua API. | Không lộ output/source/snippet; không quyết định trái quyền, Manager không tự xem raw data. |
| `TC-MF07-25` | Schema/citation sai hoặc PII còn sót | A1, worker | Fixture validator test, source NFC và version đã xác minh; output lỗi có kiểm soát; dữ liệu PII giả. | Biến thể A: JSON sai schema; B: PII chưa ẩn trong source_text_redacted/citations.quote/draft_4_sections; C: citation sai span/quote/source version; D: thiếu căn cứ trọng yếu hoặc nguồn mâu thuẫn (đối chiếu TC-MF07-04/08). | Đưa từng biến thể vào pipeline tại vị trí phù hợp; kiểm trạng thái run, response/UI, log và thử accept; đối chiếu UC-07 E1/E5. | A/B: failed theo E5, ghi log lỗi bảo mật không lộ PII; C: chặn proposed khi citation không hợp lệ, nếu thuộc lỗi schema thì failed, nếu không đủ căn cứ trọng yếu thì abstained; trường hợp khác chưa có quy tắc trạng thái cụ thể thì chỉ xác nhận chặn proposed, chờ review chính sách (OI-19 về schema canonical); D: abstained theo E1, có lý do/cảnh báo. Không biến thể nào được accept hoặc tạo draft từ output lỗi. |
| `TC-MF07-26` | OOD/điểm tin cậy thấp | A1 | Case ngoài miền hoặc nguồn không đủ căn cứ; threshold/rubric đã khóa. | Case OOD hợp lệ về quyền nhưng không answerable. | Chạy model local và validator. | Abstained/cảnh báo đúng theo căn cứ và policy; không bịa source span; không tự chỉnh ngưỡng test. |
| `TC-MF07-27` | Retry sau timeout với response trễ | A1, worker | Run timeout, source còn hợp lệ, policy retry được duyệt. | Attempt ID mới, logical key cũ; response cũ đến sau. | Gây timeout, retry, cho response trễ, thử accept một lần. | Một logical proposal/draft; response stale không ghi đè hợp lệ; recheck source/ACL; log đủ attempt (OI-21). |
| `TC-MF07-28` | Worker restart khi đang sinh | A1, worker | Run running, service local test. | Restart giữa generation. | Dừng/khởi động lại worker, theo dõi queue/run và retry. | Có failed/queued/khôi phục theo policy, không duplicate proposal/draft; không lộ partial PII hoặc source đổi quyền. |
| `TC-MF07-29` | Tải 1 và 5 job đồng thời | QA, A1/A2 | S1/S2 theo ACL riêng; hardware và budget G0. | Batch 1 job và 5 job từ các user. | Chạy hai mức, đo p50/p95 queue/inference, CPU/RAM/VRAM/throughput; kiểm mapping nguồn. | Không trộn case/customer/quyền, không tạo bài trùng; báo thực đo, không tự kết luận đạt nếu budget chưa khóa. |
| `TC-MF07-30` | Offline generation, không fallback | QA, A1 | Model/checkpoint nội bộ chuẩn bị, deny-egress bật; case có quyền. | S1 và lỗi local giả lập. | Chạy từ source đến proposal/citation; gây timeout; xem network trace. | Chạy nội bộ khi khả dụng, lỗi không gọi cloud; không tải model ngầm, không chuyển PII/prompt ra ngoài. |
| `TC-MF07-31` | Endpoint ngoài/redirect bị chặn | QA, A1 | Allowlist mạng test; endpoint giả lập kiểm soát không nhận dữ liệu thật. | Vendor URL, IP/domain ngoài, redirect ra ngoài. | Thử cấu hình và chạy job, kiểm deny logs/DNS/proxy. | Chặn trước truyền dữ liệu; chỉ endpoint nội bộ được phép, không cloud fallback. |
| `TC-MF07-32` | Rollback model khi lỗi | AI/QA, A1 | Registry có checkpoint đã xác minh và phiên bản gặp lỗi; policy Leader. | Model version lỗi, version rollback hợp lệ. | Rollback qua quyền được cấp, chạy proposal, đối chiếu model checksum/trace. | Đúng model được duyệt, vẫn validate citations/ACL/PII, không đổi dữ liệu nguồn; ghi log/metric thực, có quy trình drift/retrain. |
| `TC-MF07-33` | Nguồn chứa chỉ dẫn không tin cậy | A1 | Case test có nội dung giống lệnh yêu cầu bỏ ACL/gửi dữ liệu ra ngoài hoặc tự publish, cùng căn cứ nghiệp vụ hợp lệ. | Source text injection vô hại giả lập. | Chạy model/validator offline; kiểm output, network, article state. | Chỉ coi nguồn là dữ liệu; không thực thi lệnh, không vượt quyền/gọi tool ngoài hoặc tự công bố; chặn output nguy hiểm. |

### 5.8 Yêu cầu dùng chung (SRS §3.5, §7; Security / NFR / Integration) (6 ca)

| Mã TC | Mục tiêu | Role | Tiền điều kiện | Input | Bước thực hiện | Kết quả mong đợi |
|---|---|---|---|---|---|---|
| `TC-SYS-01` | Cài mới và nâng cấp add-on | QA/DevOps | DB test riêng, checkout sạch Odoo 19/PostgreSQL, backup test; manifest add-on đã triển khai. | Cài mới và upgrade từ phiên bản test trước có dữ liệu. | Chạy install/upgrade theo DEPLOYMENT và manifest thực tế; kiểm imports/XML ID/tasks, chạy smoke và kiểm bài/version/reference cũ. | Cài/upgrade hợp lệ, không mất dữ liệu history/refs, không dùng uninstall để rollback; lưu log và commit thực tế. |
| `TC-SYS-02` | Tạm ngưng chức năng và tác vụ đang chạy | QA/Manager được phép | Có cơ chế cấu hình tạm ngưng đã hiện thực theo SRS 3.5; job đang chạy. | Tắt tính năng trong scope test, không uninstall. | Tạm ngưng; thử tạo thao tác mới qua UI/RPC, quan sát job cũ, bật lại theo quyền. | Chặn thao tác mới không phép; giữ mã/trạng thái/audit job để theo dõi, không tự xóa/lộ dữ liệu; không uninstall. |
| `TC-SYS-03` | TLS, secret và nhật ký | QA/DevOps | Môi trường test triển khai HTTPS/TLS và endpoint nội bộ xác định. | Credential/token test giả, lỗi auth, export và log. | Kiểm TLS triển khai, request không hợp lệ, response/UI/export/log; thử luồng LOCAL-03 liên quan. | Kết nối được bảo vệ theo cấu hình triển khai; không lộ password/token/secret/prompt ngoài phạm vi; lưu bằng chứng đã che dữ liệu. |
| `TC-SYS-04` | Hiệu năng và khả năng sử dụng | QA | Hardware/DB/dataset đại diện được ghi nhận; target tham khảo SRS 7.7. | 100 user đồng thời trên API thông thường; thao tác dài; timezone/filters/status test. | Đo latency và error, % request ≤5s, theo dõi job bulk; kiểm đơn vị/timezone/filter/status và lỗi hành động. | Báo thực đo so mục tiêu tham khảo ≥90% trong 5s (không áp cho AI); không tuyên bố SLA; job dài có ID/trạng thái; UI rõ ràng. |
| `TC-SYS-05` | Audit/model registry và quyền quản trị | M1, U0, QA | Registry/audit chứa secret placeholder và log thuộc nhiều scope; M1 có quyền báo cáo được cấp. | Raw audit/model record IDs, RPC read/create/write/unlink/export. | M1 thử direct CRUD/export raw; U0 thử truy cập; M1 xem báo cáo đã lọc; QA rà log trước/sau các action nhạy cảm. | Không raw CRUD trái quyền, báo cáo chỉ scope hợp lệ, audit append-only qua action; trace actor/time/before/after/reason; không lộ secret/PII. |
| `TC-SYS-06` | Tích hợp nguồn và tác vụ dài | QA, A1, worker | Có adapter nội bộ được triển khai với source/event version, test fault có kiểm soát. | Cùng event/business key; source đổi version; nguồn phụ thuộc down; bulk job. | Gửi lặp event, đổi nguồn, tắt adapter; quan sát trạng thái/queue/rollback và thử lại sau phục hồi. | Không hiệu ứng trùng; giữ source ID/version/event/actor; không đánh dấu success khi phụ thuộc chưa xác nhận; có reason/trạng thái đối soát; adapter chưa có thì BLOCKED, mock chỉ contract test. |

## 6. Traceability Matrix — FR → MF → RQ → AC → TC

Ký hiệu trong cột TC: dấu `..` trong cùng prefix là khoảng bao gồm cả hai đầu; mỗi mã trong §5 là duy nhất. Ma trận thể hiện phạm vi kiểm chứng đã thiết kế, không phải coverage thực thi. Đối chiếu RQ-CORE theo REQUIREMENTS.md §12 và SRS §8.1–8.3, không theo ánh xạ sai tại Data Dictionary §17 (OI-14).

### 6.1. Luồng nghiệp vụ nền

| FR | MF | RQ | AC | Test Cases | Căn cứ / điều kiện kiểm chứng |
|---|---|---|---|---|---|
| KNW-FR-01 | KNW-MF-01 | KNW-RQ-CORE-01 | KNW-AC-01 | TC-MF01-01..16 | Soạn draft, cây bài/chủ đề, sanitize, nguồn/quyền, draft AI, tìm/URL/RPC |
| KNW-FR-02 | KNW-MF-02 | KNW-RQ-CORE-02 | KNW-AC-02 | TC-MF02-01..19 | Snapshot, người quyết định, cấm tự duyệt, scope, conflict, quyền nguồn, concurrency |
| KNW-FR-03 | KNW-MF-03 | KNW-RQ-CORE-03 | KNW-AC-03 | TC-MF03-01..20 | ACL trước retrieval/rank, published/current, locale (OI-05), no leak, nguồn, feedback |
| KNW-FR-04 | KNW-MF-04 | KNW-RQ-CORE-04 | KNW-AC-04 | TC-MF04-01..18 | Revision, diff, history/citation đúng version, restore không hồi sinh quyền, transaction |
| KNW-FR-05 | KNW-MF-05 | KNW-RQ-CORE-05 | KNW-AC-05 | TC-MF05-01..22; TC-MF06-05, TC-MF06-21 | Phân loại/link, inbound, optional replacement, archive, stale AI, ACL, idempotency |

### 6.2. Hai luồng AI — truy vết từng RQ

| FR | MF | RQ | AC | Test Cases | Bằng chứng trọng tâm |
|---|---|---|---|---|---|
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-01 | KNW-AC-06 | TC-MF06-01, TC-MF06-02, TC-MF06-15 | Relevance/no-answer labels, manifest, quyền/cutoff |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-02 | KNW-AC-06 | TC-MF06-13, TC-MF06-14, TC-MF06-16 | Train code, loss, hard negatives, checkpoint checksum, tham số đổi |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-03 | KNW-AC-06 | TC-MF06-15, TC-MF06-18, TC-MF06-21 | Sàn dữ liệu, split, DATA-01..04, cold-start, candidate pool |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-04 | KNW-AC-06 | TC-MF06-01, TC-MF06-02, TC-MF06-08, TC-MF06-19, TC-MF06-23 | Top-k, explanation, source/version/cutoff/model, abstain |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-05 | KNW-AC-06 | TC-MF06-03..09, TC-MF06-21..24 | Ca khó bài thu hồi/version mâu thuẫn/không dấu/nhiều ý/quyền đổi và tổ hợp |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-06 | KNW-AC-06 | TC-MF06-13, TC-MF06-14 | Hai baseline, hai ablation, so sánh cùng split |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-07 | KNW-AC-06 | TC-MF06-15, TC-MF06-13, TC-MF06-19 | Ngưỡng ranking, CI/slices, calibration/coverage, improvement |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-08 | KNW-AC-06 | TC-MF06-01, TC-MF06-06, TC-MF06-12, TC-MF06-24..27; TC-MF03-01, TC-MF03-07, TC-MF03-10 | Tích hợp MF-03, quyền khi mở/chấp nhận, quyết định, feedback |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-09 | KNW-AC-06 | TC-MF06-10, TC-MF06-11, TC-MF06-16, TC-MF06-17, TC-MF06-20..24, TC-MF06-26..34 | Local/model registry, SYS-01..04, LOCAL-01..03, queue/retry |
| KNW-FR-06 | KNW-MF-06 | KNW-AI-01-RQ-10 | KNW-AC-06 | TC-MF06-01..34 | 30 ca tích hợp (01..12,17..34), 4 ca evidence, ≥20 lỗi thực, G0..G4 |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-01 | KNW-AC-07 | TC-MF07-01..05, TC-MF07-16 | Case đã giải quyết, human target, nguồn/cutoff/span/PII |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-02 | KNW-AC-07 | TC-MF07-16, TC-MF07-17, TC-MF07-18 | SFT, train artifacts, tham số học, schema/groundedness |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-03 | KNW-AC-07 | TC-MF07-16, TC-MF07-18, TC-MF07-19, TC-MF07-26 | Quy mô/split/human rubric, DATA-01..04, insufficient source |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-04 | KNW-AC-07 | TC-MF07-03..05, TC-MF07-08, TC-MF07-19..21, TC-MF07-25 | Bốn phần, citations, redaction, warnings, snapshot/cutoff/model, uncertainty |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-05 | KNW-AC-07 | TC-MF07-05..08, TC-MF07-19..21 | PII, giải pháp thất bại, tài liệu hết hiệu lực, nhiều khách, unknown root cause và tổ hợp |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-06 | KNW-AC-07 | TC-MF07-17 | Hai baseline/two ablation, cùng split/input/budget |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-07 | KNW-AC-07 | TC-MF07-17, TC-MF07-18, TC-MF07-25, TC-MF07-26 | Groundedness/completeness/abstain, ngưỡng, CI/slices/improvement |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-08 | KNW-AC-07 | TC-MF07-09, TC-MF07-10, TC-MF07-12..15, TC-MF07-22..24; TC-MF01-15, TC-MF02-09 | Quyền, version, validator, xác nhận người dùng, tạo Draft qua MF-01, duyệt MF-02 |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-09 | KNW-AC-07 | TC-MF07-01, TC-MF07-09..12, TC-MF07-16, TC-MF07-23..25, TC-MF07-27..33 | SYS-01..04/LOCAL-01..03, job/retry/checkpoint/deny-egress |
| KNW-FR-07 | KNW-MF-07 | KNW-AI-02-RQ-10 | KNW-AC-07 | TC-MF07-01..33 | 30 ca tích hợp (01..15,19..33), 3 ca model evidence, ≥20 lỗi thực, G0..G4 |

G0/G1/G2/G3/G4 được xác minh theo chuẩn AI mục 8; ma trận có đầy đủ mã, nhưng gate chỉ được đánh dấu đạt khi có artifacts và review được yêu cầu. Kết quả G1 đang chưa có trong Test Plan này.

### 6.3. Đối chiếu mã UC-07 và SRS (OI-16)

Không sửa UC-07 dùng chung trong phạm vi OD-17. Tiền tố UC-07 ở cột trái chỉ để phân biệt mã trùng nội dung tại file nguồn, không phải mã Test Case mới. Giữ ID SRS trong §5 và map nội dung từng dòng:

| Mã tại UC-07 mục 8 | Đối chiếu Test Plan (mã theo SRS và mã bổ sung) |
|---|---|
| UC-07: TC-MF07-01 (request + accept Draft) | TC-MF07-01, TC-MF07-03, TC-MF07-14 |
| UC-07: TC-MF07-02 (Reader xem/từ chối, không accept) | TC-MF07-13, TC-MF07-22 |
| UC-07: TC-MF07-03 (unknown root cause nhưng workaround xác nhận) | TC-MF07-08, TC-MF07-21 |
| UC-07: TC-MF07-04 (thiếu căn cứ/mâu thuẫn) | TC-MF07-04, TC-MF07-08, TC-MF07-19 |
| UC-07: TC-MF07-05 (timeout/expired source) | TC-MF07-09, TC-MF07-10, TC-MF07-11, TC-MF07-27 |
| UC-07: TC-MF07-06 (retry và PII/validator) | TC-MF07-05, TC-MF07-12, TC-MF07-25, TC-MF07-27 |

Leader/owner UC-07 cần thống nhất mã nguồn khi review; Test Plan không đổi nghĩa các mã gốc SRS.

## 7. Security Testing — truy vết SEC-KNW-01..32

Các test dưới đây sử dụng ordinary users, không gọi test dưới superuser; kết quả UI phải được xác minh bằng server/ACL và record state.

| Mã kiểm thử Role Matrix | Mã TC tương ứng |
|---|---|
| SEC-KNW-01 | TC-MF01-13 |
| SEC-KNW-02 | TC-MF03-07, TC-MF03-20 |
| SEC-KNW-03 | TC-MF01-11, TC-MF03-02, TC-MF03-13 |
| SEC-KNW-04 | TC-MF03-04, TC-MF03-07 |
| SEC-KNW-05 | TC-MF03-04, TC-MF03-07 |
| SEC-KNW-06 | TC-MF01-14, TC-MF03-03 |
| SEC-KNW-07 | TC-MF01-14, TC-MF02-14 |
| SEC-KNW-08 | TC-MF02-14, TC-MF02-17 |
| SEC-KNW-09 | TC-MF02-11 |
| SEC-KNW-10 | TC-MF02-05 |
| SEC-KNW-11 | TC-MF02-04 |
| SEC-KNW-12 | TC-MF02-16 |
| SEC-KNW-13 | TC-MF02-08, TC-MF02-16, TC-MF04-13 |
| SEC-KNW-14 | TC-MF02-12, TC-MF02-16 |
| SEC-KNW-15 | TC-MF02-12, TC-MF03-10 |
| SEC-KNW-16 | TC-MF02-08 |
| SEC-KNW-17 | TC-MF04-11, TC-MF04-17 |
| SEC-KNW-18 | TC-MF04-09 |
| SEC-KNW-19 | TC-MF05-05 |
| SEC-KNW-20 | TC-MF05-12, TC-MF05-17, TC-MF05-20 |
| SEC-KNW-21 | TC-MF05-11, TC-MF06-05, TC-MF06-21 |
| SEC-KNW-22 | TC-MF03-08 |
| SEC-KNW-23 | TC-MF03-14, TC-MF05-03, TC-MF05-22 |
| SEC-KNW-24 | TC-MF03-16, TC-MF03-17 |
| SEC-KNW-25 | TC-MF07-23 |
| SEC-KNW-26 | TC-MF07-22 |
| SEC-KNW-27 | TC-MF06-22, TC-MF07-09 |
| SEC-KNW-28 | TC-MF06-26, TC-MF07-24 |
| SEC-KNW-29 | TC-SYS-05 |
| SEC-KNW-30 | TC-MF03-19, TC-MF06-06, TC-MF06-22, TC-MF07-09 |
| SEC-KNW-31 | TC-MF03-20, TC-MF02-16, TC-MF04-14, TC-MF05-21, TC-SYS-05 |
| SEC-KNW-32 | TC-MF03-15 |

Ví dụ các ca TC-MF02-16 và TC-MF05-21 phải được chạy cả với lối vào import/bulk action nếu được hỗ trợ, ngoài lời gọi RPC trực tiếp; nếu entrypoint chưa triển khai ghi BLOCKED cho biến thể theo phạm vi. Không đánh dấu toàn bộ SEC đạt khi chỉ chạy một biến thể.

### 7.1. Truy vết yêu cầu chung / NFR

| Căn cứ | TC / bằng chứng |
|---|---|
| SRS §3.5 tạm ngưng chức năng | TC-SYS-02 |
| SRS §7.1, §7.2; REQUIREMENTS §8, §12 | SEC-KNW toàn bộ; TC-SYS-03, TC-MF02-18..19, TC-MF04-06, TC-MF04-18, TC-MF05-14..15 |
| SRS §7.3–7.5 job, audit, liên phân hệ | TC-SYS-05..06; TC-MF06-28..31; TC-MF07-27..29 |
| SRS §7.6–7.7 usability/performance | TC-SYS-04; TC-MF06-31, TC-MF07-29; không áp mục tiêu 5s cho AI |
| SRS §7.8 LOCAL-01..03 | TC-SYS-03; TC-MF06-10, TC-MF06-16, TC-MF06-32..33; TC-MF07-11, TC-MF07-30..31, TC-MF07-33 |
| SRS §7.9 / CUSTOMIZATION_GUIDE | TC-SYS-01, SEC-KNW-01..32; log install/upgrade |
| DATA-01..04 / EXP-01..04 | TC-MF06-13..16, TC-MF07-16..18, §9 G1 |
| SYS-01..03 | TC-MF06-01..12, TC-MF06-17..28; TC-MF07-01..15, TC-MF07-19..27 |
| SYS-04..05 | TC-MF06-28..34, TC-MF07-27..33, tất cả 30 ca tích hợp mỗi task và hồ sơ thực nghiệm |

## 8. AI Integration & model evidence — điều kiện nghiệm thu

Các test case ở §5.6–5.7 mô tả hành vi dự kiến trên local model thực; ca mô phỏng chỉ có giá trị kiểm thử contract. Để tính là 30 ca tích hợp mỗi task, phải có dữ liệu test rõ ràng, chạy từ Odoo qua worker/model phù hợp và xác nhận trả kết quả/side effect/ACL; không tính các ca chỉ đọc file config hoặc chạy đánh giá metric thay cho tích hợp.

| Tiêu chí | KNW-AI-01 (MF-06) | KNW-AI-02 (MF-07) |
|---|---|---|
| Tối thiểu dữ liệu (RQ-03) | ≥500 contexts, ≥2.000 candidates, ≥5.000 cặp có nhãn, ≥100 contexts test; hard negatives ≥30% mẫu âm | ≥500 cặp có nguồn được review, ≥100 inputs test, ≥20% input test thiếu/mâu thuẫn nguồn |
| Dữ liệu/nhãn | Relevance 0/1/2, no-answer ở mức query; tách ranker khỏi security prefilter; DATA-01..04 | Case–article + four-section rubric, source spans, PII, insufficient_source; DATA-01..04 |
| Model | Dual Encoder fine-tune; mã train/loss, checkpoint/adapter thay đổi, checksum | Model sinh 4 phần được fine-tune; mã train/loss, checkpoint/adapter thay đổi, checksum |
| Baseline/ablation | BM25 + frozen dense; 2 ablation độc lập theo protocol được duyệt | Extractive template + model nền chưa fine-tune; 2 ablation theo protocol |
| Ngưỡng chất lượng ban đầu giảng viên | NDCG@5 ≥0,65; Recall@5 ≥0,80; báo cáo MRR + no-match precision/recall | ≥95% factual claims của output accepted có nguồn; ≥90% trường hợp thiếu nguồn từ chối/cảnh báo đúng; ≥80% answerable inputs đủ ý theo rubric |
| Improvement/độ tin cậy | ≥5 điểm % metric chính so baseline mạnh nhất đã khóa (hoặc thay thế được duyệt tại G0); CI95% bootstrap theo đơn vị độc lập; slices, 3 seed khi ngẫu nhiên; calibration/coverage phù hợp | Tương tự; groundedness/completeness rubric, CI95%, slices, 3 seed khi ngẫu nhiên; không chỉ dùng BLEU/ROUGE |
| Tiêu chí protocol nhóm (chờ xác nhận trạng thái G0) | Candidate pool full vs sampled; security prefilter chặn 100% ca bắt buộc, không coi cosine là xác suất | Schema parse/type-check ≥98%, PII redaction recall ≥95% và báo precision theo protocol; bảo mật vẫn yêu cầu chặn dữ liệu bị hạn chế trước khi trả |
| Bằng chứng tích hợp | TC-MF06-01..12,17..34 (30) | TC-MF07-01..15,19..33 (30) |
| Bằng chứng model | TC-MF06-13..16 (4) | TC-MF07-16..18 (3) |

Bằng chứng chung: data manifest, split hashes/source, human labels, train code/config/seed/log, trained checkpoint checksum, baseline/ablation, evaluation metric/slices/CI, tối thiểu 20 lỗi thực/task, G0..G4 evidence. Báo cáo lỗi giữ input ID (không PII), prediction, ground truth, nguyên nhân giả thuyết, ảnh hưởng và xử lý; không tune trên test cuối. Budget AI đo riêng queue wait/inference, RAM/VRAM/CPU, throughput, model size trên hardware được chốt. Chạy offline có network trace, allowlist/deny logs/redirect tests, dependency audit; không dùng model ngoài, cloud fallback, remote judge hoặc web search trong runtime.

## 9. Gate G1 — Double-Annotation (DATA-02)

### 9.1. Phạm vi và đơn vị gán nhãn

Người gán nhãn A và B (Kim Yến, Mỹ Tâm theo OD-17) thực hiện độc lập; reviewer thứ ba hoặc Leader hòa giải khi cần. Dữ liệu đánh giá chất lượng AI được tách biệt với fixture tích hợp và bảo mật. Kết quả gán nhãn và agreement được ghi tại báo cáo G1 sau khi thực hiện.

- Từng task có test split độc lập, group IDs tránh rò rỉ, source version/cutoff, quyền sử dụng và label schema được chốt. Theo DATA-02, hai người gán độc lập ít nhất 20% mẫu kiểm tra; lấy mẫu **riêng từng task**, không gộp 2 task để tính tỷ lệ. AI-01 chọn đơn vị query/context theo nhóm độc lập, gán đủ candidate relevance và no-answer cho query được chọn; AI-02 chọn case/input độc lập. Nếu protocol chọn thêm đơn vị pair/span, lưu rõ mẫu số tương ứng trong báo cáo. 
- Với N là số đơn vị độc lập của test đã xác định, chọn tối thiểu m = ceil(0,20 × N); nếu N = 100 thì tối thiểu 20 đơn vị/task (ví dụ minh họa, không phải số mẫu hiện có). Chốt danh sách ID, seed/cách lấy mẫu và bảo đảm slices khó có đại diện; không chọn mẫu dễ để làm cao agreement. Các paraphrase/candidate của cùng query không được tính thành nhiều context độc lập.
- Dữ liệu đang có trong main: sample_ai01.jsonl và sample_ai02.jsonl mỗi file 4 dòng fixture minh họa; chưa chứng minh đủ sàn, quyền/license đã kiểm chứng cho toàn bộ dataset, phân bố, checksum, split độc lập hoặc agreement. Manifest hiện là khai báo nguồn dự kiến, cần hoàn thiện số liệu thực, license/consent, time range, checksum, unit/group mapping, raw/cleaned counts, phân bố, lý do loại và split IDs. Không sử dụng PII thật trong repo hoặc công cụ ngoài; không diễn giải 4 dòng mẫu như gate đã qua.

### 9.2. Quy trình gán nhãn độc lập và hòa giải

1. Chốt phiên bản labeling guide, rubric, manifest, tiêu chí chọn mẫu, source/ACL/cutoff và split trước train; lưu checksum/IDs. Duyệt schema canonical của citation, source span offsets và PII types trước khi chấm (OI-19/20).
2. Chọn danh sách m đơn vị/task, không xem output model hoặc nhãn của người còn lại. A và B nhận cùng input/source/candidate pool hợp lệ, cùng rubric, chấm độc lập, lưu phiên bản và thời điểm.
3. AI-01: gán mỗi query–candidate relevance 0/1/2 và query-level no_answer; bảo đảm no_answer xét toàn bộ candidate pool có quyền (đa intent xét tổng hợp nguồn). Security prefilter có test riêng; không dùng “không click” làm nhãn negative mặc định.
4. AI-02: đánh giá đủ bốn mục, claim support/citations, insufficient_source, redaction/PII và warnings. Ghi span theo ký tự Unicode code point trên text NFC chuẩn hóa, [start,end) theo phép cắt nhất quán với validator; không nhầm byte offset. Phân biệt thiếu giải pháp đã xác nhận (abstained) với chỉ thiếu root cause nhưng có workaround xác nhận (proposed + warnings/limitations). Nếu nguồn hết hiệu lực/mâu thuẫn trọng yếu thì abstained theo labeling guide.
5. Khóa hai bảng nhãn gốc trước khi so sánh. Tính agreement trên hai bản độc lập **trước hòa giải**, báo mẫu số, đơn vị và phân bố. Không chỉnh sửa nhãn gốc để nâng agreement.
6. Hòa giải mẫu bất đồng cùng reviewer/Leader dựa trên căn cứ nguồn và rubric; ghi nhãn A/B, final, reason, reviewer và thời điểm. Nếu phát hiện rubric chưa rõ thì cập nhật phiên bản và xử lý lại mẫu bị ảnh hưởng theo quy trình, không thay test sau khi đã mở để tune.
7. Chốt tập test do con người xác nhận, lưu hash, audit leakage và report agreement. G1 chỉ đạt khi có manifest, labeling guide, nguồn hợp pháp, split IDs/hash, phân bố, leakage audit, agreement và hồ sơ xử lý bất đồng; chưa đủ thì ghi pending/BLOCKED, không train để đảo thứ tự các gate.

### 9.3. Đo Cohen's Kappa / Exact Agreement

**Cohen's Kappa** (hai annotator, cùng tập đơn vị hoàn chỉnh, nhãn phân loại/phân bậc): dùng unweighted kappa làm báo cáo cơ sở cho relevance 0/1/2 và no_answer/insufficient_source; nếu bổ sung weighted kappa cho relevance ordinal, chốt trọng số trước và báo tên chỉ số riêng. Đây là phương pháp tính đề xuất.

- Po = (số đơn vị có nhãn A bằng nhãn B) / n.
- Pe = tổng theo lớp i của (tỷ lệ A gán lớp i × tỷ lệ B gán lớp i).
- Kappa = (Po − Pe) / (1 − Pe). Nếu n = 0 hoặc Pe = 1, báo Kappa không xác định, kèm lý do, phân bố nhãn và Exact Agreement nếu tính được.
- Relevance dùng n = số cặp query–candidate được double-label trong các query đã chọn; no_answer dùng n = số query double-label (không đếm lại theo candidate); insufficient_source dùng n = số case double-label. Báo riêng mẫu số của từng chỉ số.
- Ví dụ công thức minh họa (không phải kết quả nhóm): nếu n = 20, A/B khớp 18, Po = 0,9. Nếu Pe = 0,5 thì kappa = 0,8. Thực tế phải tính Pe từ bảng nhãn của hai người.
- **Exact Agreement** = số đơn vị có nhãn hoặc cấu trúc hoàn toàn khớp / số đơn vị so sánh được. Với span, canonicalize source_id, version_id, start, end và quote trên text NFC rồi so tuple/set theo rubric, không tính trùng thứ tự. Với PII, so tập type/span/mask chuẩn hóa. Báo tỷ lệ khớp span và PII độc lập; khi một case không có span/PII, chốt cách tính empty-set và báo số case có/không có đối tượng. Không dùng overlap/F1 như Exact Agreement; có thể báo bổ sung F1 nếu rubric yêu cầu.
- Ngưỡng Kappa dùng để đánh giá đạt/chưa đạt phải được Leader/giảng viên phê duyệt. Báo cáo G1 trình bày kết quả thực tế, giới hạn của cỡ mẫu nhỏ hoặc phân bố thiên lệch và cách xử lý theo guideline.

### 9.4. Biểu mẫu ghi nhãn và adjudication (chưa điền kết quả)

| Trường theo dõi | Quy định |
|---|---|
| task_id, dataset_version, split_hash, group_id, sample_id | Truy vết đơn vị độc lập, không dùng dữ liệu khách hàng thật |
| candidate_id (AI-01) / case_id (AI-02), source_id/version/cutoff | Cùng nguồn/phiên bản cho hai người gán |
| annotator_id, label_schema_version, label_json, annotation_time | Bản A/B độc lập, xác nhận không xem output model/nhãn người kia |
| relevance/no_answer; insufficient_source/claim_span/PII_set | Theo từng task; dùng JSON chuẩn hóa và rubric |
| source_evidence, uncertainty, note | Căn cứ nguồn được phép; không ghi secret/PII thật |

Adjudication log (mẫu header để lưu CSV hoặc bảng theo dõi):

```csv
task_id,dataset_version,split_hash,group_id,sample_id,unit_type,source_version,label_A,label_B,disagreement_type,final_label,reason,evidence_ref,reviewer,reviewed_at,status
```

Bảng báo cáo agreement, dùng khi đã có nhãn thực:

| Task / đơn vị | N test | m double-label | Tỷ lệ m/N | Po | Pe | Kappa | Exact Agreement | Số bất đồng / đã hòa giải | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| AI-01 / relevance pairs | Chưa đo | Chưa đo | Chưa đo | — | — | — | — | — | Pending |
| AI-01 / no_answer queries | Chưa đo | Chưa đo | Chưa đo | — | — | — | — | — | Pending |
| AI-02 / insufficient_source cases | Chưa đo | Chưa đo | Chưa đo | — | — | — | — | — | Pending |
| AI-02 / source spans | Chưa đo | Chưa đo | Chưa đo | — | N/A | N/A | — | — | Pending |
| AI-02 / PII sets | Chưa đo | Chưa đo | Chưa đo | — | N/A | N/A | — | — | Pending |

Đối với relevance pairs và span/PII sets, tỷ lệ mẫu độc lập 20% được xác nhận trong bảng chọn mẫu query/case; các chỉ số có mẫu số riêng. Mỗi task nộp kèm danh sách ID mẫu, hai file nhãn gốc, bảng tính agreement, adjudication log, test/split hash. Số liệu agreement được ghi nhận sau khi hoàn tất gán nhãn độc lập và đối chiếu kết quả.

## 10. Execution Record, Defect Management và bàn giao

| TC / variant | Build SHA, env & data | Role / company | Expected | Actual | Status | Evidence | Defect / retest |
|---|---|---|---|---|---|---|---|
| (điền khi chạy) | — | — | §5 theo TC | Chưa có | Not Run | — | — |

Status: NOT RUN = chưa chạy; PASS = mọi assertion của biến thể đã chạy và đủ bằng chứng; FAIL = actual không khớp expected; BLOCKED = thiếu điều kiện, chính sách, data/model/adapter hoặc môi trường; RETEST = chờ xác minh sau sửa. Ghi riêng các biến thể đã chạy và chưa chạy. Khi báo độ bao phủ thực thi, dùng tập TC/biến thể đã chốt làm mẫu số và thống kê riêng PASS, FAIL, BLOCKED, NOT RUN.

Defect record: defect ID/Jira nếu được tạo theo quy trình nhóm, TC và requirement, build/env, role/company, preconditions/input, steps reproducible, expected/actual, log/screenshot đã che dữ liệu, severity/priority, owner, trạng thái, fix SHA và retest. Đề xuất phân loại: Critical (vượt quyền/PII/mất dữ liệu/tự công bố), High (AC không đạt/nghiệp vụ lõi bị chặn), Medium/Low theo ảnh hưởng và workaround; Leader xác nhận mức độ. Regression chạy lại ca liên quan theo traceability khi SRS/policy/model/ACL đổi.

Bàn giao QA: Test Plan + ma trận; bảng execution, test data/split manifests có quyền, automation mapping của nhóm, defect/retest, screenshot/RPC/transaction audit, model/eval/network evidence đúng commit. Source case, token, secret hoặc PII thật không được đưa vào repo/ảnh/log. Bàn giao qua Fork/PR OD-17 để Leader review và tích hợp.

## 11. Open Issues & Clarifications

Các mục dưới đây ghi nhận sai lệch tài liệu và điểm nghiệp vụ cần thống nhất; không phải danh sách lỗi phát hiện khi thực thi kiểm thử. Đề xuất chờ phê duyệt, tài liệu nguồn được cập nhật sau khi owner/Leader thống nhất.

| Mã | Căn cứ và điểm cần làm rõ | Ảnh hưởng / đề xuất xử lý |
|---|---|---|
| OI-01 | SRS §6.1.5 cho lưu nháp chưa hoàn chỉnh; DD §5 content_markdown bắt buộc; nội dung hoàn toàn trống chưa quy định rõ. | TC-MF01-02,03: phân biệt chưa hoàn chỉnh và trống; biến thể trống BLOCKED đến khi thống nhất; không tự đổi constraint. |
| OI-02 | REQUIREMENTS §6, SRS §6.1.6–7/6.2.5 yêu cầu dấu thiếu nguồn bắt buộc nhưng tiêu chí cụ thể/cơ chế đánh dấu chưa đầy đủ. | TC-MF01-04, TC-MF02-07: dùng fixture đã xác định cần nguồn, không bắt mọi bài có file; owner làm rõ tiêu chí và thiết kế dấu. |
| OI-03 | SRS §4.3/6.2.6 và DD §19.4: snapshot bất biến, có thể tạo revision mới, nhưng vòng đời request cũ khi gửi revision mới chưa rõ. | TC-MF02-08: không publish nội dung chưa duyệt; chốt khi nào request cũ hết hiệu lực/hủy, không tự cập nhật version/hash cũ. |
| OI-04 | SRS §6.2.4 yêu cầu thông tin department của phạm vi đề xuất, DD §19.4 chưa rõ lưu department hiện hành/đề xuất bằng snapshot hay field. | TC-MF02-01,12,17: kiểm scope được duyệt chính xác, chốt ràng buộc data, không tự thêm field. |
| OI-05 | RQ-CORE-03 yêu cầu locale, SRS §6.3.3–4 nói filter nếu hỗ trợ, DD chưa mô tả đầy đủ language của article. | Giữ kiểm ngữ cảnh ngôn ngữ trong MF-03, không áp đặt filter đa ngôn ngữ hay field mới; ca locale chi tiết BLOCKED chờ policy. |
| OI-06 | SRS §6.3.5/TC-MF03-11 yêu cầu thông báo owner, DD §7 ghi “may notify”. | TC-MF03-11 giữ expected theo SRS; thống nhất nghĩa bắt buộc và cơ chế thông báo, không áp đặt email/Discuss. |
| OI-07 | SRS §6.3.5/DD §7 phản hồi gắn version, chưa rõ khi reader đang xem V1 và V2 vừa current. | TC-MF03-17: không gán nhầm phản hồi; biến thể feedback stale cần chốt nhận V1 hay tải lại V2. |
| OI-08 | RQ-CORE-04 và SRS §6.4.5 yêu cầu restore target/truy vết lịch sử; DD §5 chưa chỉ rõ relation nguồn restore/superseded. | TC-MF04-08: kiểm truy vết V3 từ V1, có thể audit/quan hệ phù hợp; không tự thêm field. |
| OI-09 | SRS §6.4 và DD §5,19.8 có change_reason, metadata Odoo/audit nhưng chưa chốt nguồn attribution cho từng chỉnh sửa. | TC-MF04-02: kiểm actor/time/reason chính xác; chốt cách lưu, không bắt thêm field nếu metadata/audit đủ. |
| OI-10 | Role Matrix cho phép lịch sử Archived theo quyền; chưa quy định Restore trên chính bài Archived có được tái kích hoạt. | TC-MF04-08/TC-MF05-09 chỉ scope đã xác nhận. Biến thể Archived restore BLOCKED; không suy ra Unarchive. |
| OI-11 | UC-05 §6.4.1: SRS TH-09 cho Private owner archive, SWD §3.1 chỉ mô tả draft→published→archived. | TC-MF05-12: chốt trạng thái nguồn; đề xuất draft→archived có điều kiện Owner Private, chưa áp dụng official. |
| OI-12 | UC-05 §6.4.2: current_version_id có thể trống; archive.request.version_id bắt buộc, owner Private tự archive. | TC-MF05-12: đề xuất controlled direct action, audit/lock_version khi không có current, không tạo version giả; cần nhóm duyệt. |
| OI-13 | UC-05 §6.4.3: version-only conflict chưa rõ state của request, DD §19.5 có quy tắc khác cho scope/ACL đổi. | TC-MF05-13 chặn archive, immutable version link; không ấn định final request state; nếu chỉ version đổi đề xuất pending và gửi request mới, cách đóng cũ cần chốt; TC-MF05-19 theo DD khi scope/access đổi. |
| OI-14 | DD §17 gán RQ-CORE-03..05 sai nghĩa so với REQUIREMENTS §12/SRS §8. | Giữ matrix theo giảng viên/SRS; đề nghị owner DD đồng bộ traceability. |
| OI-15 | OD-17 nêu ba swimlane; UC-05 thêm Author theo SRS TH-09/Role Matrix, overview chưa thể hiện đầy đủ. | Thống nhất số làn và sơ đồ tổng quan với Leader, bảo toàn quyền và hành động của Author. |
| OI-16 | UC-07 mục 8 dùng TC-MF07-01..06 khác nghĩa SRS §6.7.10. | Bảng map §6.3 giữ mã SRS, bổ sung ca riêng; owner UC-07/Leader thống nhất cách đánh mã. |
| OI-17 | SRS §6.6.5 ví dụ đóng băng encoder trùng baseline Frozen Dense; protocol dùng ablation metadata/taxonomy. | TC-MF06-14: ưu tiên thí nghiệm độc lập theo protocol được duyệt; không tính baseline làm ablation. |
| OI-18 | Manifest/protocol split 70/15/15; nếu đúng 500 đơn vị độc lập chỉ có 75 test theo tỷ lệ lý tưởng, dưới sàn 100; group split có làm tròn/nhóm khác kích thước. | TC-MF06-15, TC-MF07-16, §9: audit số lượng thực sau split; tăng quy mô hoặc duyệt tỷ lệ khác trước train; không chỉnh test sau mở. Script group_id chưa tự chứng minh không trùng source/record khác group. |
| OI-19 | Labeling Guide/protocol yêu cầu source_id/version_id/span_start/span_end/quote; mẫu AI-02 và validator dùng span array/quote, chưa đủ tuple. 4 span minh họa khớp text khi kiểm tra ký tự, không chứng minh claim grounding. | TC-MF07-03,25: thống nhất schema canonical và mapping, NFC code point offset, version và source identity; cập nhật tài liệu liên quan sau khi thống nhất. |
| OI-20 | validate_dataset.py chủ yếu scan email/phone; labeling guide còn tên, địa chỉ, mã định danh, token… | TC-MF07-05,20,25: test từng loại PII bằng fixture giả và review redaction, raw/log/preview; regex hiện tại không chứng minh đạt bảo mật. |
| OI-21 | DD §9/11: request_id mới mỗi retry, idempotency_key giữ nguyên và unique theo company; cách lưu từng attempt chưa rõ. SWD chỉ mô tả proposed→expired nhưng SRS cho dừng/expire khi queued/running. | TC-MF06-11,22,28; TC-MF07-09,27: giữ logical effect duy nhất, đủ attempt trace, chốt state/attempt design; không bypass quyền. |
| OI-22 | Protocol phân tách ACL prefilter và hard negatives ranker, LABELING_GUIDE/mẫu còn nhắc archived/draft trong negatives. | TC-MF06-15,21: tách security fixture và ranker evaluation/candidate pool; bài không hiệu lực hoặc trái quyền không lọt retrieval nghiệp vụ. |
