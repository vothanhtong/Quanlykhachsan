"""Trang /admin/: quản lý danh mục. Đơn đặt và hóa đơn chỉ xem, để không bỏ qua quy tắc trong services.py."""
from django.contrib import admin

from .models import DatPhong, DichVu, HoaDon, KhachHang, LoaiPhong, Phong

admin.site.site_header = "Quản trị khách sạn"


@admin.register(LoaiPhong)
class LoaiPhongAdmin(admin.ModelAdmin):
    list_display = ["ten", "suc_chua", "gia_dem"]


@admin.register(Phong)
class PhongAdmin(admin.ModelAdmin):
    list_display = ["so_phong", "loai", "tinh_trang"]
    list_filter = ["loai", "tinh_trang"]


@admin.register(KhachHang)
class KhachHangAdmin(admin.ModelAdmin):
    list_display = ["ho_ten", "sdt"]
    search_fields = ["ho_ten", "sdt"]


@admin.register(DichVu)
class DichVuAdmin(admin.ModelAdmin):
    list_display = ["ten", "gia", "dang_ban"]


class ChiXemAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(DatPhong)
class DatPhongAdmin(ChiXemAdmin):
    list_display = ["id", "khach", "ngay_nhan", "ngay_tra", "trang_thai"]
    list_filter = ["trang_thai"]


@admin.register(HoaDon)
class HoaDonAdmin(ChiXemAdmin):
    list_display = ["id", "dat_phong", "tong", "lap_luc", "nguoi_lap"]
