# Quản lý khách sạn

Ứng dụng quản lý khách sạn viết bằng Django 5.2, Bootstrap 5.3.3 và Chart.js 4.6.3. Toàn bộ thư viện giao diện, phông chữ và cơ sở dữ liệu (SQLite ở chế độ WAL) được đóng gói sẵn trong dự án để chạy hoàn toàn offline trên máy cá nhân hoặc mạng nội bộ (LAN). Yêu cầu Python 3.12 trở lên.

## Chạy lần đầu

Mở Terminal (PowerShell hoặc Command Prompt trên Windows) trong thư mục dự án (thư mục chứa file `manage.py`). Dự án chạy 100% offline, không cần kết nối Internet sau khi đã cài đặt gói Python.

### Cách 1: Dùng `uv` và `.venv` (khuyên dùng)

```powershell
uv sync
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py tao_du_lieu_mau
.venv\Scripts\python.exe manage.py runserver
```

Trên Linux/macOS:

```bash
uv sync
.venv/bin/python manage.py migrate
.venv/bin/python manage.py tao_du_lieu_mau
.venv/bin/python manage.py runserver
```

### Cách 2: Dùng `venv` và `pip` chuẩn

```bash
python3 -m venv venv               # Windows: python -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py tao_du_lieu_mau
python manage.py runserver
```

Khi thấy dòng `Starting development server at http://127.0.0.1:8000/`, mở trình duyệt vào `http://127.0.0.1:8000`.
Dừng server bằng **Ctrl + C**.

Khi chép dự án sang máy khác, không chép thư mục `.venv`/`venv`, `staticfiles/` hay các file `db.sqlite3*`. Trên máy mới, chạy lại các lệnh cài đặt và khởi tạo ở trên.

## Tài khoản mẫu

| Vai trò | Tên đăng nhập | Mật khẩu | Được dùng |
|---|---|---|---|
| Quản lý | `quanly` | `Quanly@2026` | Mọi trang, gồm Doanh thu và Danh mục (`/admin/`) |
| Lễ tân | `letan` | `Letan@2026` | Lịch phòng, Đơn đặt, Đặt phòng, Khách hàng; không xem được Doanh thu |

Hai tài khoản này chỉ phục vụ chạy thử trên máy cá nhân: lệnh `tao_du_lieu_mau` không chạy khi `DEBUG=0`.
Khi đưa vào sử dụng thực tế, hãy đổi mật khẩu hoặc tạo tài khoản riêng trong `/admin/`.

## Những lần chạy sau

Môi trường đã cài sẵn, chỉ cần chạy server:

```powershell
cd thư-mục-dự-án
.venv\Scripts\python.exe manage.py runserver
```

Hoặc nếu dùng `venv`:

```bash
source venv/bin/activate           # Windows: venv\Scripts\activate
python manage.py runserver
```

Muốn chạy ở cổng khác: `.venv\Scripts\python.exe manage.py runserver 8001`, rồi mở `http://127.0.0.1:8001`.

### Phục vụ tệp tĩnh và chạy trong mạng nội bộ (LAN)

- **Chế độ mặc định (`DEBUG=1`)**: Django tự phục vụ toàn bộ tệp tĩnh cục bộ (`hotel/static/hotel/vendor/...`) ngay khi chạy `runserver`, không cần cấu hình thêm.
- **Khi tắt debug (`DEBUG=0`)**: dùng `python manage.py runserver --insecure` nếu chạy trực tiếp bằng `runserver` (hoặc chạy `python manage.py collectstatic --noinput` để gom tệp tĩnh về `staticfiles/` khi cấu hình qua web server riêng).
- **Truy cập từ máy khác trong mạng nội bộ (LAN)**: khai báo biến môi trường `ALLOWED_HOSTS` (cách nhau bằng dấu phẩy) và lắng nghe trên `0.0.0.0:8000`:

```powershell
$env:ALLOWED_HOSTS = "localhost,127.0.0.1,192.168.1.50"
.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

Trên Linux/macOS:

```bash
ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.50 .venv/bin/python manage.py runserver 0.0.0.0:8000
```

## Chạy kiểm thử

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test -v 2
```

Kết quả đúng kết thúc bằng dòng `OK`.

## Lỗi thường gặp

| Lỗi | Cách sửa |
|---|---|
| `No module named 'django'` | Chưa dùng đúng môi trường Python: chạy qua `.venv\Scripts\python.exe` hoặc bật `venv` trước |
| `command not found: python` | Chưa bật `venv` hoặc chưa cài Python 3.12+ vào `PATH` |
| PowerShell báo không được chạy script khi bật `venv` | Dùng thẳng `.venv\Scripts\python.exe ...`, hoặc dùng Command Prompt (`cmd`), hoặc chạy một lần `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `That port is already in use` | Đang có server khác chạy: tắt bằng Ctrl + C, hoặc chạy ở cổng khác như `runserver 8001` |
| `no such table` | Chưa tạo bảng: chạy `python manage.py migrate` |
| Đăng nhập báo sai | Chưa tạo tài khoản mẫu: chạy `python manage.py tao_du_lieu_mau` |
| Trang không tải được CSS/JS khi `DEBUG=0` | Chạy `python manage.py runserver --insecure` hoặc giữ mặc định `DEBUG=1` |
| `DisallowedHost` khi truy cập qua IP mạng LAN | Thêm IP máy chủ vào `ALLOWED_HOSTS` (ví dụ `localhost,127.0.0.1,192.168.1.50`) |

## Xóa dữ liệu để làm lại từ đầu

Các lệnh sau **xóa toàn bộ dữ liệu** (đơn đặt, khách, hóa đơn), bao gồm cả file SQLite chính và các file WAL đi kèm (`db.sqlite3-wal`, `db.sqlite3-shm`), rồi tạo lại dữ liệu mẫu:

```powershell
Remove-Item db.sqlite3* -ErrorAction SilentlyContinue
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py tao_du_lieu_mau
```

Trên Linux/macOS (hoặc Command Prompt Windows `del db.sqlite3*`):

```bash
rm -f db.sqlite3 db.sqlite3-wal db.sqlite3-shm
python manage.py migrate
python manage.py tao_du_lieu_mau
```

## Đọc code theo thứ tự này

| File | Nội dung |
|---|---|
| `hotel/models.py` | Các bảng dữ liệu |
| `hotel/services.py` | Quy tắc nghiệp vụ: phòng trống, đặt, check-in, check-out, hủy |
| `hotel/views.py`, `urls.py` | Nhận yêu cầu, trả trang |
| `hotel/templates/` | Giao diện từng trang |
| `hotel/static/hotel/giao_dien.css` | Màu, chữ, bố cục; đổi màu ở khối `:root` |
| `hotel/static/hotel/vendor/` | Thư viện giao diện và phông chữ cục bộ (Bootstrap, Chart.js, Be Vietnam Pro) |
| `hotel/admin.py` | Trang danh mục `/admin/` cho quản lý |
| `hotel/tests.py` | Kiểm thử tự động |

## Cách thêm một chức năng

1. Thêm bảng hoặc trường trong `models.py`, chạy `python manage.py makemigrations` rồi `migrate`.
2. Viết quy tắc trong `services.py`.
3. Thêm view, đường dẫn và template.
4. Viết kiểm thử trong `tests.py`.

## Gợi ý mở rộng, từ dễ đến khó

1. Tìm kiếm khách hàng, lịch sử lưu trú
2. Biểu đồ doanh thu, công suất phòng
3. Tiền cọc và nhiều hình thức thanh toán
4. Giá theo giờ, cuối tuần, ngày lễ
5. Phụ thu trả muộn, gia hạn, đổi phòng (hiện hóa đơn tính theo số đêm đã đặt)
6. Trang web cho khách tự đặt phòng

## Chuyển sang MySQL

Tạo database `khachsan` (utf8mb4), chạy `pip install mysqlclient`, đặt các biến môi trường
`DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, rồi chạy lại `migrate`.
