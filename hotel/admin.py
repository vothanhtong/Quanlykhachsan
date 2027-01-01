"""Trang /admin/: quản lý danh mục. Đơn đặt và hóa đơn chỉ xem, để không bỏ qua quy tắc trong services.py."""
import re

from django import forms
from django.contrib import admin

from .models import ChiTietDatPhong, DatPhong, DichVu, HoaDon, KhachHang, LoaiPhong, Phong

admin.site.site_header = "Quản trị khách sạn"


class LoaiPhongAdminForm(forms.ModelForm):
    class Meta:
        model = LoaiPhong
        fields = "__all__"

    def clean_suc_chua(self):
        suc_chua = self.cleaned_data.get("suc_chua")
        if suc_chua is not None and suc_chua < 1:
            raise forms.ValidationError("Sức chứa phải từ 1 người trở lên.")
        return suc_chua


class PhongAdminForm(forms.ModelForm):
    class Meta:
        model = Phong
        fields = "__all__"

    def clean_tinh_trang(self):
        tinh_trang = self.cleaned_data.get("tinh_trang")
        if (
            tinh_trang == Phong.TinhTrang.BAO_TRI
            and self.instance.pk
            and ChiTietDatPhong.objects.filter(
                phong=self.instance, dat_phong__trang_thai=DatPhong.TrangThai.DANG_O
            ).exists()
        ):
            raise forms.ValidationError("Không thể chuyển sang Bảo trì khi phòng đang có khách ở.")
        return tinh_trang


class KhachHangAdminForm(forms.ModelForm):
    class Meta:
        model = KhachHang
        fields = "__all__"

    def clean_sdt(self):
        sdt = self.cleaned_data.get("sdt", "")
        if not re.fullmatch(r"\+?\d{9,14}", sdt):
            raise forms.ValidationError("Số điện thoại chỉ gồm 9 đến 14 chữ số.")
        return sdt


@admin.register(LoaiPhong)
class LoaiPhongAdmin(admin.ModelAdmin):
    form = LoaiPhongAdminForm
    list_display = ["ten", "suc_chua", "gia_dem"]


@admin.register(Phong)
class PhongAdmin(admin.ModelAdmin):
    form = PhongAdminForm
    list_display = ["so_phong", "loai", "tinh_trang"]
    list_filter = ["loai", "tinh_trang"]


@admin.register(KhachHang)
class KhachHangAdmin(admin.ModelAdmin):
    form = KhachHangAdminForm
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
