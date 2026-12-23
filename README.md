# Quản lý khách sạn (source khởi đầu)

Django 5.2, Bootstrap 5, mặc định dùng SQLite nên không cần cài cơ sở dữ liệu. Cần Python 3.10 trở lên.

## Chạy lần đầu

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py tao_du_lieu_mau
python manage.py runserver
```

Mở http://127.0.0.1:8000 và đăng nhập bằng một trong hai tài khoản mẫu do lệnh `tao_du_lieu_mau` tạo:

| Vai trò | Tên đăng nhập | Mật khẩu | Được dùng |
|---|---|---|---|
| Quản lý | `quanly` | `Quanly@2026` | Mọi trang, gồm Doanh thu và Danh mục (`/admin/`) |
| Lễ tân | `letan` | `Letan@2026` | Lịch phòng, Đơn đặt, Đặt phòng, Khách hàng; không xem được Doanh thu |

Hai tài khoản này chỉ để chạy thử trên máy cá nhân: lệnh `tao_du_lieu_mau` không chạy khi `DEBUG` tắt.
Khi đưa lên server, hãy tạo tài khoản thật với mật khẩu khác.

Giao diện tải Bootstrap và phông chữ từ CDN nên máy cần có mạng.

Chạy kiểm thử: `python manage.py test`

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
