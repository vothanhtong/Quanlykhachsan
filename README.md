# Quản lý khách sạn (source khởi đầu)

Django 5.2, Bootstrap 5, mặc định dùng SQLite nên không cần cài cơ sở dữ liệu. Cần Python 3.10 trở lên.

## Chạy lần đầu

Máy cần Python 3.10 trở lên và có mạng, vì giao diện tải Bootstrap và phông chữ từ CDN.
Mở Terminal (Windows: Command Prompt) trong thư mục dự án, tức thư mục có file `manage.py`, rồi chạy lần lượt:

```bash
python3 -m venv venv               # tạo môi trường riêng cho dự án (Windows: python -m venv venv)
source venv/bin/activate           # bật môi trường (Windows: venv\Scripts\activate)
pip install -r requirements.txt    # cài Django
python manage.py migrate           # tạo các bảng trong cơ sở dữ liệu
python manage.py tao_du_lieu_mau   # tạo 9 phòng, 4 dịch vụ và 2 tài khoản mẫu
python manage.py runserver         # chạy web
```

Khi thấy dòng `Starting development server at http://127.0.0.1:8000/`, mở trình duyệt vào http://127.0.0.1:8000.
Dừng server bằng **Ctrl + C**.

Khi chép dự án sang máy khác, không chép thư mục `venv` (chỉ chạy được trên máy đã tạo ra nó) và file `db.sqlite3`.
Ở máy mới, chạy lại các lệnh trên.

## Tài khoản mẫu

| Vai trò | Tên đăng nhập | Mật khẩu | Được dùng |
|---|---|---|---|
| Quản lý | `quanly` | `Quanly@2026` | Mọi trang, gồm Doanh thu và Danh mục (`/admin/`) |
| Lễ tân | `letan` | `Letan@2026` | Lịch phòng, Đơn đặt, Đặt phòng, Khách hàng; không xem được Doanh thu |

Hai tài khoản này chỉ để chạy thử trên máy cá nhân: lệnh `tao_du_lieu_mau` không chạy khi `DEBUG` tắt.
Khi đưa lên server, hãy tạo tài khoản thật với mật khẩu khác.

## Những lần chạy sau

Môi trường đã cài rồi, mỗi lần chỉ cần bật lại và chạy server:

```bash
cd thư-mục-dự-án
source venv/bin/activate           # Windows: venv\Scripts\activate
python manage.py runserver
```

Đầu dòng lệnh hiện `(venv)` nghĩa là môi trường đã bật.
Muốn chạy ở cổng khác: `python manage.py runserver 8001`, rồi mở http://127.0.0.1:8001.

## Chạy kiểm thử

Bật môi trường như trên rồi chạy `python manage.py test`. Kết quả đúng kết thúc bằng dòng `OK`.

## Lỗi thường gặp

| Lỗi | Cách sửa |
|---|---|
| `No module named 'django'` | Chưa bật môi trường: chạy `source venv/bin/activate` (Windows: `venv\Scripts\activate`) |
| `command not found: python` | Chưa bật môi trường. Bật `venv` trước, hoặc dùng `python3` |
| Windows báo không tìm thấy `python` | Cài Python từ python.org, nhớ tích ô "Add python.exe to PATH" khi cài |
| PowerShell báo không được chạy script khi bật `venv` | Dùng Command Prompt (cmd) thay cho PowerShell, hoặc chạy một lần `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `That port is already in use` | Đang có server khác chạy: tắt nó bằng Ctrl + C, hoặc chạy `python manage.py runserver 8001` |
| `no such table` | Chưa tạo bảng: chạy `python manage.py migrate` |
| Đăng nhập báo sai | Chưa tạo tài khoản mẫu: chạy `python manage.py tao_du_lieu_mau` |
| Trang hiện chữ trơn, không có màu | Máy không có mạng nên không tải được Bootstrap và phông chữ |

## Xóa dữ liệu để làm lại từ đầu

Các lệnh sau **xóa toàn bộ dữ liệu** (đơn đặt, khách, hóa đơn) rồi tạo lại dữ liệu mẫu:

```bash
rm db.sqlite3                      # Windows: del db.sqlite3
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
