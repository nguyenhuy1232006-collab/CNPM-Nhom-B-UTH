# Hướng dẫn triển khai Odoo 19.0 + PostgreSQL 15 (Docker Compose)

## 1. Image Digest thực tế
odoo:19.0: odoo@sha256:0b0bac1f55c6d36fbad228601eba490ba7ac819d8e08eb8c25221675ebc10de7
postgres:15: postgres@sha256:3b20550d48c2ef3e63b1ad306b2189e13cea84344278a91d40ad1ece79ccea81


## 2. Khởi chạy môi trường

### Bước 1: Tạo file cấu hình cục bộ
cp .env.example .env
cp config/odoo.conf.example config/odoo.conf
*(Trên Windows PowerShell có thể dùng Copy-Item thay cho cp.)*
Sau đó đổi mật khẩu trong .env (ODOO_DB_PASSWORD) và config/odoo.conf (admin_passwd).

### Bước 2: Kiểm tra và khởi chạy container
docker compose config --quiet
docker compose up -d
docker compose ps
Đợi service db chuyển sang trạng thái healthy, sau đó mở trình duyệt truy cập http://localhost:8069.

### Bước 3: Kiểm tra dữ liệu và mount addon
docker compose exec web ls -la /mnt/extra-addons

### Bước 4: Tạo Database odoo_lab và odoo_test
Mở trình duyệt: http://localhost:8069/web/database/manager
Nhập Master Password (chính là admin_passwd trong config/odoo.conf).
Tạo database odoo_lab (dùng để chạy lab/demo) và odoo_test (dùng để chạy test tự động).

## 3. Lệnh cài đặt, nâng cấp và kiểm thử addon
Cài đặt và chạy unit test cho addon erp_knowledge_student trên database odoo_test:
docker compose run --rm web odoo -d odoo_test -i erp_knowledge_student --test-enable --stop-after-init --no-http

Khi cần nâng cấp (upgrade) sau khi sửa code addon, đổi -i thành -u:
docker compose run --rm web odoo -d odoo_test -u erp_knowledge_student --test-enable --stop-after-init --no-http

## 4. Hướng dẫn Backup & Restore database (ZIP)

### Backup
Truy cập http://localhost:8069/web/database/manager.
Chọn nút Backup bên cạnh database cần sao lưu (ví dụ odoo_lab).
Nhập Master Password, chọn định dạng zip (includes filestore) -> bấm Backup để tải file .zip về máy.


### Restore
Truy cập http://localhost:8069/web/database/manager.
Bấm Restore Database.
Nhập Master Password, chọn file .zip đã backup, đặt tên Database Name mới -> bấm Continue.

### Chạy automated tests (`OD-18` - `TestKnowledgeCore`)

```powershell
docker compose exec web odoo --db_host=db --db_user=odoo --db_password=odoo --addons-path=/usr/lib/python3/dist-packages/odoo/addons,/mnt/extra-addons -d test_od18 -u erp_knowledge_student --http-port=8070 --test-enable --test-tags /erp_knowledge_student:TestKnowledgeCore --stop-after-init --without-demo=True
```