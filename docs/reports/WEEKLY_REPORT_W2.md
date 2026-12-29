# WEEKLY REPORT — TUẦN 2 (SPRINT 2 / KNOWLEDGE CORE, USE CASES & AI GATE G1 FOUNDATION)

## 1. Thông tin chung

| Hạng mục                        | Nội dung                                                                                                                                                                                                                        |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Nhóm thực hiện**              | Nhóm B — Môn Công nghệ Phần mềm (UTH)                                                                                                                                                                                           |
| **Đề tài / Phân hệ**            | **Knowledge (Kho tri thức nội bộ)** — Add-on `custom_addons/erp_knowledge_student`                                                                                                                                              |
| **Nền tảng kỹ thuật**           | Odoo 19.0 Community (`Dockerfile.odoo`: `markdown-it-py==4.4.0`, `nh3==0.3.8`) + PostgreSQL 15 (Docker Compose) · AI Pipeline Python 3.10+ (`LOCAL-01..03`)                                                                      |
| **Kỳ báo cáo**                  | Tuần 2: **23/12/2026 – 29/12/2026** (`OD Sprint 2`: 23/12 – 29/12/2026)                                                                                                                                                         |
| **Mục tiêu tuần (Sprint Goal)** | Hoàn thiện 7/7 đặc tả Use Case & sơ đồ Swimlane (`KNW-MF-01..07`), hiện thực bộ 13 model cốt lõi + phân quyền Odoo 19 (ACL/Record Rules), chạy pass bộ automated tests trên Docker và dựng xong pipeline dữ liệu AI **Gate G1**. |
| **Quản lý dự án**               | Jira Space `Odoo19` (`OD`) · GitHub [`CNPM-Nhom-B-UTH`](https://github.com/nguyenhuy1232006-collab/CNPM-Nhom-B-UTH)                                                                                                             |
| **Trạng thái Sprint 2**         | **COMPLETED — Hoàn thành 6/6 task (`31/31` Story Points — 100%) đúng hạn 29/12/2026**                                                                                                                                           |
| **Người tổng hợp**              | Nguyễn Hữu Huy (Tech Lead / Git & Jira Integrator)                                                                                                                                                                              |

---

## 2. Mục đích & Kết quả đạt được trong Sprint 2

### 2.1. Mục đích của Tuần 2

Sau khi hoàn tất **Gate G0** ở Tuần 1 và dựng kiểm tra chạy thực tế môi trường Odoo 19.0 Docker (`localhost:8069`) sẵn sàng nghiệm thu Gate G0 (buổi `23/12/2026` giảng viên chưa kiểm tới nhóm), Nhóm B triển khai đồng thời 4 mũi trọng tâm trong Sprint 2:

1. **Chuẩn hóa phân tích nghiệp vụ theo yêu cầu môn học:** Mỗi thành viên trực tiếp đảm nhận tối thiểu 1 Main Flow (`KNW-MF-01..07`), bàn giao đủ Đặc tả Use Case (Luồng chính, Luồng thay thế, Ngoại lệ) và Sơ đồ Swimlane (`.drawio` + `.png`) đồng bộ từ sơ đồ tổng quan `USE_CASE_OVERVIEW`.
2. **Hiện thực tầng dữ liệu, nghiệp vụ & bảo mật cốt lõi trên Odoo 19:** Xây dựng trọn bộ 13 models `erp.knowledge.*`, bộ render & lọc XSS Markdown (`markdown-it-py==4.4.0` + `nh3==0.3.8`), phân quyền 4 vai trò (`Reader / Author / Editor / Manager`), cách ly multi-company và giới hạn phạm vi `private / department / company`.
3. **Đảm bảo chất lượng bằng kiểm thử có thể tái lập:** Lập bộ `docs/TEST_PLAN.md` (**168 test cases** UAT truy vết `FR/MF/RQ/AC`) và triển khai automated tests chạy thật bằng người dùng thường (không dùng `sudo()` để né quyền) trên Docker Odoo 19.
4. **Dựng hạ tầng kiểm định dữ liệu AI Gate G1:** Hoàn thiện manifest nguồn dữ liệu, mẫu JSONL chuẩn hóa và 2 script kiểm lỗi schema/PII/citation span/rò rỉ tập chia (`validate_dataset.py`, `split_dataset.py`) làm nền tảng mở rộng dữ liệu thực ở Sprint 3.

### 2.2. Chỉ số hoàn thành thực tế trên GitHub, Jira & Docker Audit

- **Jira (`OD Sprint 2`):** `6/6` task `Done` (`31/31` Story Points — hoàn tất 100% đúng hạn `29/12/2026`).
- **GitHub (`main` @ `aa52f4c`):** **6 Pull Requests đã review & merge sạch** (`#9`, `#10`, `#12`, `#13`, `#14`, `#15`), **1 PR trùng nhánh đã đóng gọn** (`#11`), **0 nhánh thừa**, tổng cộng **75 file sạch** (tăng +50 file trong Sprint 2, **0 file dính UTF-8 BOM**).
- **Kiểm định tích hợp toàn nhóm trên Docker Odoo 19 (`odoo-knowledge:19.0` + PostgreSQL 15):**
  - Build `Dockerfile.odoo`: **PASS (`rc=0`)** — cài đầy đủ `markdown-it-py==4.4.0`, `nh3==0.3.8`.
  - Cấu trúc module: **13/13 models**, **70 XML IDs** (0 broken `ref`), **33 dòng ACL** (0 model thiếu quyền).
  - Cài mới (`-i erp_knowledge_student`): **PASS (`rc=0`)** — **`0 failed, 0 error(s) of 39 tests`** (2.52s).
  - Nâng cấp (`-u erp_knowledge_student`): **PASS (`rc=0`)** — **`0 failed, 0 error(s) of 39 tests`** (2.02s).
  - Kiểm định AI Gate G1 (`validate_dataset.py` & `split_dataset.py` cho `KNW-AI-01` & `KNW-AI-02`): **4/4 PASS (`rc=0`, `0 error(s)`, `leak_free=True`)**.

### 2.3. Chi tiết kết quả & Đánh giá Effort từng thành viên

| Mã Jira     | Thành viên (GitHub)                            | Điểm | PR / Commits trên `main`                                              | Sản phẩm bàn giao (Deliverables)                                                                                                                                                                                                                      |  Effort  | Nhận xét đánh giá                                                                                                                                  |
| ----------- | ---------------------------------------------- | :--: | --------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------: | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`OD-14`** | **Nguyễn Hữu Huy** (`nguyenhuy1232006-collab`) |  3   | **PR #9** (`1fe2bbc` → merge `99b8c59` · 23/12) + 5 merge commits     | `TEMPLATE_USE_CASE.md`, `USE_CASE_OVERVIEW.drawio/.png`, `UC-02_KNW-MF-02.md`, `SWIMLANE_KNW-MF-02.drawio/.png`; dựng & kiểm tra chạy thực tế Docker Odoo 19 sẵn sàng nghiệm thu; review sâu 5 PR & chạy kiểm định tích hợp Docker toàn nhóm.        | **110%** | Merge PR đầu tiên ngay `23/12` làm mẫu chuẩn cho cả nhóm; kiểm soát chất lượng review & kiểm định tích hợp sát sao (`39/39 tests PASS`).           |
| **`OD-15`** | **Phan Tấn Phát** (`phatpt518980-del`)         |  8   | **PR #13** (3 commits `d874f9e` → `303a2ef`, merge `2f203f6` · 28/12) | 24 files: 8 core models (`topic`, `article`, `article.version`, `review.request`, `tag`, `reference`, `audit.log`, `review.reject.wizard`), views/menus, `markdown_utils.py`, `Dockerfile.odoo`, `compose.yaml`, `od15_rules.xml`, `UC-01/04`, 2 Swimlanes. | **110%** | Khối lượng code lớn nhất Sprint (`+3,031` dòng, 8 SP), xử lý nghiêm túc toàn bộ góp ý bảo mật Markdown/ACL và đóng gói Docker mượt.                |
| **`OD-19`** | **Trần Mỹ Tâm** (`tamtm835912-sudo`)           |  5   | **PR #10** (24 commits, merge `304ff03` · 24/12; đóng PR #11)         | 10 files: `UC-07_KNW-MF-07.md`, `SWIMLANE_KNW-MF-07.drawio/.png` (3 lanes), `dataset_manifest.json`, `sample_ai01/02.jsonl`, `validate_dataset.py`, `split_dataset.py`, `ai/README.md`, `ai/requirements.txt`.                                        | **110%** | Nộp rất sớm (merge ngày `24/12`), sửa trọn 5 lỗi kỹ thuật AI (span UTF-8 NFC, PII scan, label `0/1/2`, leakage check) trong cùng một ngày.         |
| **`OD-17`** | **Kim Yến** (`kyen-p`)                         |  5   | **PR #12** (`aee8618` → merge `8865851` · 27/12)                      | 4 files (`+1,615` dòng): `UC-05_KNW-MF-05.md`, `SWIMLANE_KNW-MF-05.drawio/.png` (4 lanes), `docs/TEST_PLAN.md` (168 test cases truy vết FR/MF/RQ/AC + giao thức Double-Annotation G1).                                                                | **110%** | Chất lượng tài liệu & sơ đồ xuất sắc, đạt chuẩn ngay vòng review đầu tiên (0 lỗi phải sửa lại).                                                   |
| **`OD-16`** | **Thủy Nguyễn** (`thuyntt515094-tech`)         |  5   | **PR #15** (3 commits `d2439e7` → `4bd9e8d`, merge `aa52f4c` · 29/12) | 8 files: `UC-03_KNW-MF-03.md`, `SWIMLANE_KNW-MF-03.drawio/.png`, 5 models (`article.link`, `feedback`, `archive.request`, `source.case`, `source.case.note`), `security/rules.xml`, `ir.model.access.csv`.                                             | **100%** | Sơ đồ Swimlane đẹp chuẩn mực, xử lý triệt để các lỗi review phân quyền & rebase sạch sau PR #13; phần seed/demo data chuyển tiếp sang Sprint 3.    |
| **`OD-18`** | **Quân Hoàng** (`Louhoang227`)                 |  5   | **PR #14** (8 commits `15683bf` → `862c9fc`, merge `dadab36` · 29/12) | 7 files: `UC-06_KNW-MF-06.md`, `SWIMLANE_KNW-MF-06.drawio/.png` (light theme), `test_knowledge_core.py` (22 real core/security tests), `test_knowledge_mf06.py` (15 tests), cập nhật `docs/DEPLOYMENT.md`.                                             | **100%** | Bổ sung bộ 22 test thật cho core/security chạy PASS 100% trên Odoo 19; lưu ý lần sau tạo PR từ fork cá nhân và nộp sớm hơn giờ chốt Sprint.       |

---

## 3. Các vấn đề gặp phải & Giải pháp xử lý (Issues & Resolutions)

### 3.1. Vấn đề về Quản trị dự án, Quy trình & Hạ tầng

|   #   | Vấn đề thực tế                                                                                                                                             | Ảnh hưởng                                                             | Giải pháp đã áp dụng & Kết quả                                                                                                                                             |
| :---: | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1** | Sáng `23/12`, khi khởi động Docker kiểm tra sẵn sàng nghiệm thu Gate G0, Postgres báo `password authentication failed for user "odoo"` do volume cũ lệch mật khẩu. | Không thể truy cập `localhost:8069` trên máy cục bộ.                  | Chạy `docker compose down -v && docker compose up -d` làm sạch volume cũ → Odoo 19 khởi động sạch trên `127.0.0.1:8069`, sẵn sàng nghiệm thu.                              |
| **2** | Phát sinh 3 sự cố thao tác Git nhỏ: `OD-19` mở trùng 2 PR (`#10` & `#11`) kèm nhánh phụ; `OD-18` push nhánh trực tiếp lên repo chính; `OD-16` để PR ở trạng thái Draft. | Rối danh sách PR/branch và tạm khóa nút Merge trên GitHub.            | Đóng sạch PR #11, xóa nhánh thừa sau khi merge PR #10 & PR #14, chuyển PR #15 sang `Ready for review` trước khi merge → repo giữ duy nhất nhánh `main` sạch sẽ.            |
| **3** | PR #13 (`OD-15`), PR #15 (`OD-16`) và PR #14 (`OD-18`) có phụ thuộc chéo vào models/security nên phải tích hợp tuần tự vào cuối Sprint (`28–29/12`).       | Rủi ro xung đột file và lỗi runtime khi gộp code 3 nhánh vào `main`. | Merge tuần tự `PR #13` → Thủy/Quân kéo `main` về kiểm thử → Leader chạy kiểm định tích hợp tổng trên Docker (`-i`/`-u` + 39/39 tests PASS) trước khi bấm merge cuối cùng. |

### 3.2. Vấn đề kỹ thuật phát hiện & khắc phục qua Code/Doc Review

|    Task     | Lỗi kỹ thuật phát hiện khi Review                                                                                                                                         | Cách khắc phục đã xác minh trước khi Merge                                                                                                                                         |
| :---------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`OD-19`** | Sơ đồ `KNW-MF-07` ban đầu vẽ dạng Use Case thay vì Swimlane 3 làn; 3/4 `citations.span` lệch offset UTF-8; `validate_dataset.py` chưa quét PII trên `draft_4_sections`; thang nhãn sai (`0..3` thay vì `0/1/2`); thiếu `requirements.txt`. | Vẽ lại Swimlane 3 làn chuẩn Draw.io, chỉnh chính xác offset UTF-8 NFC (`[82,176]`, `[84,138]`, `[76,180]`, `[0,50]`), bổ sung quét PII toàn văn, chuẩn hóa nhãn `0/1/2`, thêm assertion `leak_free=True` và `requirements.txt` (`3db1ec5`). |
| **`OD-15`** | `diff_text` dùng chuỗi thoát `\\n` thay vì xuống dòng thật `\n`; thiếu bước render + sanitize HTML chống XSS; thiếu `action_cancel`; trường `scope` chưa vào `protected_fields`; thiếu record rules cho Editor. | Sửa `diff_text`, xây `markdown_utils.py` (`markdown-it-py==4.4.0` + `nh3==0.3.8`) kèm `Dockerfile.odoo`, thêm `action_cancel`, khóa `scope` trong `protected_fields`, bổ sung rule cho Editor (`303a2ef`). |
| **`OD-16`** | `archive.request.action_approve` ghi trực tiếp bỏ qua `_set_workflow_values` và thiếu chặn tự duyệt/xung đột phiên bản; quyền `source.case` của Manager bị cấp ghi/xóa thay vì chỉ đọc; Reader/Author thiếu `perm_read` trên `feedback`. | Sửa `action_approve` dùng `_set_workflow_values` + chặn Editor tự duyệt/xung đột phiên bản, hạ quyền Manager trên `source.case` về `1,0,0,0` (read-only), tách rule đọc `feedback` rõ cho Reader/Author và merge sạch `upstream/main` (`5363594`, `4bd9e8d`). |
| **`OD-18`** | `UC-06` & Swimlane gọi nhầm tên model (`erp.knowledge.ai.query`) và trạng thái (`processing`); ảnh PNG export bị nền tối khó đọc; thiếu test thật cho core models sau khi `OD-15` vào `main`. | Sửa đúng tên model `erp.knowledge.ai.run` / `proposal` & trạng thái `running`, xuất lại PNG nền sáng rõ nét, viết thêm **22 core & security tests** trong `test_knowledge_core.py` chạy PASS 100% trên Docker (`862c9fc`). |

### 3.3. Hạng mục chuyển tiếp minh bạch sang Sprint 3 (Non-blocking Carry-over)

1. **Dữ liệu seed & demo (`OD-16`):** Điền dữ liệu mẫu thực tế vào `data/knowledge_data.xml` và `demo/knowledge_demo.xml` (hiện đang là file khung) và gom gọn `security/rules.xml` với `security/od15_rules.xml`.
2. **Mở rộng độ phủ automated tests (`OD-18`):** Bổ sung test cho `review.request` (MF-02), `article.link`/`feedback`/`archive.request`/`source.case` (MF-03/05) và test chặn XSS trên `markdown_utils.py`.
3. **Hoàn thiện nhỏ tài liệu & Docker (`OD-15`, `OD-18`):** Chèn link `SWIMLANE_KNW-MF-04.png` vào `UC-04`, dọn cảnh báo `UndefinedVar: $PYTHONPATH` ở dòng 16 `Dockerfile.odoo`, bổ sung bước `docker compose build` và thay placeholder mật khẩu mẫu trong `docs/DEPLOYMENT.md`.

---

## 4. Đánh giá Teamwork & Bài học rút ra (Retrospective)

- **Điểm làm tốt:**
  - Duy trì tỷ lệ hoàn thành **100% đúng hạn hai Sprint liên tiếp** (`Sprint 1: 6/6 task`, `Sprint 2: 6/6 task`).
  - Quy trình Review kỹ thuật thực chất tiếp tục phát huy hiệu quả rõ rệt: bắt được lỗi bảo mật ACL, XSS, xung đột phiên bản và lỗi offset dữ liệu AI **trước khi gộp vào `main`**.
  - Kiểm định tích hợp cuối Sprint bằng chạy Docker thật (`-i`/`-u` + automated test) bảo chứng cho độ ổn định của toàn module.
- **Điểm cần cải thiện ở Sprint 3:**
  - Các task code có phụ thuộc chéo (Backend ↔ Security ↔ QA Test) cần chốt mốc PR sớm hơn (`ngày 4–5 của Sprint`) để có đủ thời gian review & chạy test tích hợp, tránh dồn vào sát sáng ngày cuối Sprint.
  - Tuân thủ nghiêm ngặt quy trình mở PR từ **fork cá nhân** (không push nhánh lên repo chính) và kiểm tra trạng thái PR (`Ready for review`, không để quên ở `Draft`).

---

## 5. Kế hoạch Tuần tới — `OD Sprint 3` (30/12/2026 – 05/01/2027)

Trọng tâm Sprint 3 là **hoàn thiện 100% UI/Demo/Test cho Knowledge Core (MF-01..05)**, **chốt cổng dữ liệu AI Gate G1** (thu thập đủ ngưỡng + Double-Annotation ≥ 20%) và **khởi động huấn luyện Baseline Gate G2** cho `KNW-AI-01` & `KNW-AI-02`:

| Vai trò / Thành viên                          | Trọng tâm công việc Sprint 3 (30/12/2026 – 05/01/2027)                                                                                                                                   |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Nguyễn Hữu Huy** _(Tech Lead / Integrator)_ | Hoàn tất `WEEKLY_REPORT_W2.md`, khởi chạy `OD Sprint 3` trên Jira, chuẩn hóa UI/UX tích hợp các luồng MF-01..05, review & kiểm định tích hợp Docker toàn module.                        |
| **Phan Tấn Phát** _(Odoo Backend 1)_          | Hoàn thiện giao diện & luồng thao tác người dùng cuối cho MF-01, MF-02, MF-04 (chuyển trạng thái, wizard từ chối, so sánh diff & restore trực quan), dọn `Dockerfile.odoo` & `UC-04`.   |
| **Thủy Nguyễn** _(Odoo Backend 2 & Security)_ | Bổ sung views/actions cho `article.link`, `feedback`, `archive.request`, `source.case`; điền dữ liệu mẫu thật `knowledge_data.xml` & `knowledge_demo.xml`; gom gọn bộ record rules.      |
| **Quân Hoàng** _(QA / Security & DevOps)_     | Mở rộng bộ automated tests phủ kín MF-02, MF-03, MF-05, kiểm thử XSS (`markdown_utils`), kiểm thử IDOR/RPC/export và cập nhật hoàn chỉnh `docs/DEPLOYMENT.md`.                          |
| **Kim Yến** _(BA Lead / QA Nghiệp vụ)_        | Thực hiện kiểm thử UAT vòng 1 theo `docs/TEST_PLAN.md` (MF-01..05) và phối hợp cùng Mỹ Tâm hoàn thành **Double-Annotation ≥ 20%** (tính hệ số đồng thuận Cohen's Kappa / F1) chốt **G1**. |
| **Trần Mỹ Tâm** _(AI / Data Engineer)_        | Thu thập, làm sạch và gán nhãn đầy đủ bộ dữ liệu **Gate G1** (đạt chuẩn không PII, `leak_free=True`), đồng thời triển khai kịch bản huấn luyện & đánh giá **Baseline Gate G2** cho AI-01/AI-02. |

---

## 6. Biên bản Họp Tuần 2 (Weekly Meeting Minutes)

- **Thời gian:** 22:30 ngày 29/12/2026 (Thứ Ba)
- **Hình thức:** Online qua Google Meet
- **Thành phần tham dự:** **Đủ 6/6 thành viên** (Nguyễn Hữu Huy, Kim Yến, Phan Tấn Phát, Quân Hoàng, Thủy Nguyễn, Trần Mỹ Tâm).
- **Nội dung trao đổi & Thống nhất:**
  1. Tổng kết hoàn thành **6/6 task `OD Sprint 2` (`31/31 SP`)**, thông qua kết quả kiểm định tích hợp Docker Odoo 19 (`39/39 tests PASS`, `0 failed, 0 errors`).
  2. Công bố và thống nhất bảng đánh giá Effort Sprint 2 (`Huy 110%`, `Phát 110%`, `Tâm 110%`, `Yến 110%`, `Thủy 100%`, `Quân 100%`) cùng 3 hạng mục carry-over minh bạch sang Sprint 3.
  3. Rút kinh nghiệm quy trình Git (luôn mở PR từ fork cá nhân, bỏ trạng thái Draft khi sẵn sàng, đẩy PR sớm hơn mốc chốt) và chốt kế hoạch triển khai **`OD Sprint 3` (30/12/2026 – 05/01/2027)**.
