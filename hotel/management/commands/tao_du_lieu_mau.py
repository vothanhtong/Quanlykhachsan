"""Tạo dữ liệu mẫu: python manage.py tao_du_lieu_mau (chạy lại nhiều lần không bị trùng)."""
from django.conf import settings
from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError

from hotel.models import DichVu, LoaiPhong, Phong

# Tài khoản chỉ để chạy thử trên máy cá nhân.
TAI_KHOAN = [("quanly", "Quanly@2026", "Quản lý"), ("letan", "Letan@2026", "Lễ tân")]


class Command(BaseCommand):
    help = "Tạo loại phòng, phòng, dịch vụ và hai tài khoản mẫu"

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Không tạo tài khoản mẫu khi DEBUG đang tắt.")

        for ten, suc_chua, gia, so_phong in [
            ("Phòng đơn", 1, 350000, ["101", "102", "103"]),
            ("Phòng đôi", 2, 500000, ["201", "202", "203", "204"]),
            ("Phòng gia đình", 4, 900000, ["301", "302"]),
        ]:
            loai, _ = LoaiPhong.objects.get_or_create(
                ten=ten, defaults={"suc_chua": suc_chua, "gia_dem": gia}
            )
            for so in so_phong:
                Phong.objects.get_or_create(so_phong=so, defaults={"loai": loai})

        for ten, gia in [("Nước suối", 10000), ("Giặt ủi (kg)", 30000), ("Ăn sáng", 60000), ("Thuê xe máy (ngày)", 150000)]:
            DichVu.objects.get_or_create(ten=ten, defaults={"gia": gia})

        quan_ly, _ = Group.objects.get_or_create(name="Quản lý")
        quan_ly.permissions.set(Permission.objects.filter(content_type__app_label="hotel"))
        Group.objects.get_or_create(name="Lễ tân")

        for ten, mat_khau, nhom in TAI_KHOAN:
            user, moi = User.objects.get_or_create(username=ten, defaults={"is_staff": nhom == "Quản lý"})
            if moi:
                user.set_password(mat_khau)
                user.save()
            user.groups.add(Group.objects.get(name=nhom))
            self.stdout.write(f"{nhom}: {ten} / {mat_khau if moi else '(giữ mật khẩu hiện có)'}")
        self.stdout.write(self.style.SUCCESS("Xong dữ liệu mẫu."))
