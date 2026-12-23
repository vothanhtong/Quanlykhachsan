"""Các bảng dữ liệu. Tiền lưu bằng số nguyên (VNĐ)."""
from django.conf import settings
from django.db import models


class LoaiPhong(models.Model):
    ten = models.CharField("Tên loại", max_length=100, unique=True)
    suc_chua = models.PositiveSmallIntegerField("Sức chứa", default=2)
    gia_dem = models.PositiveIntegerField("Giá một đêm")

    class Meta:
        verbose_name = verbose_name_plural = "Loại phòng"

    def __str__(self):
        return self.ten


class Phong(models.Model):
    class TinhTrang(models.TextChoices):
        SAN_SANG = "SAN_SANG", "Sẵn sàng"
        DANG_DON = "DANG_DON", "Đang dọn"
        BAO_TRI = "BAO_TRI", "Bảo trì"

    so_phong = models.CharField("Số phòng", max_length=10, unique=True)
    loai = models.ForeignKey(LoaiPhong, on_delete=models.PROTECT, verbose_name="Loại phòng")
    tinh_trang = models.CharField(
        "Tình trạng", max_length=10, choices=TinhTrang.choices, default=TinhTrang.SAN_SANG
    )

    class Meta:
        ordering = ["so_phong"]
        verbose_name = verbose_name_plural = "Phòng"

    def __str__(self):
        return self.so_phong


class KhachHang(models.Model):
    ho_ten = models.CharField("Họ tên", max_length=150)
    sdt = models.CharField("Số điện thoại", max_length=20, unique=True)
    so_giay_to = models.CharField("Số giấy tờ", max_length=30, blank=True)

    class Meta:
        verbose_name = verbose_name_plural = "Khách hàng"

    def __str__(self):
        return f"{self.ho_ten} ({self.sdt})"


class DatPhong(models.Model):
    class TrangThai(models.TextChoices):
        DA_DAT = "DA_DAT", "Đã đặt"
        DANG_O = "DANG_O", "Đang ở"
        DA_TRA = "DA_TRA", "Đã trả phòng"
        DA_HUY = "DA_HUY", "Đã hủy"

    khach = models.ForeignKey(KhachHang, on_delete=models.PROTECT, verbose_name="Khách hàng")
    ngay_nhan = models.DateField("Ngày nhận")
    ngay_tra = models.DateField("Ngày trả")
    trang_thai = models.CharField(
        "Trạng thái", max_length=10, choices=TrangThai.choices, default=TrangThai.DA_DAT
    )
    ghi_chu = models.TextField("Ghi chú", blank=True)
    tao_luc = models.DateTimeField("Tạo lúc", auto_now_add=True)

    class Meta:
        ordering = ["-tao_luc"]
        verbose_name = verbose_name_plural = "Đặt phòng"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ngay_tra__gt=models.F("ngay_nhan")), name="ngay_tra_sau_ngay_nhan"
            )
        ]

    def __str__(self):
        return f"#{self.pk} - {self.khach.ho_ten}"

    @property
    def so_dem(self):
        return (self.ngay_tra - self.ngay_nhan).days

    @property
    def tien_phong(self):
        return sum(ct.gia for ct in self.chi_tiet.all()) * self.so_dem

    @property
    def tien_dich_vu(self):
        return sum(sd.thanh_tien for sd in self.su_dung_dich_vu.all())

    @property
    def tong_tien(self):
        return self.tien_phong + self.tien_dich_vu


class ChiTietDatPhong(models.Model):
    dat_phong = models.ForeignKey(DatPhong, on_delete=models.CASCADE, related_name="chi_tiet")
    phong = models.ForeignKey(Phong, on_delete=models.PROTECT, related_name="chi_tiet")
    gia = models.PositiveIntegerField("Giá lúc đặt")  # không lấy lại từ LoaiPhong

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["dat_phong", "phong"], name="mot_phong_mot_lan_moi_don")
        ]


class DichVu(models.Model):
    ten = models.CharField("Tên dịch vụ", max_length=100, unique=True)
    gia = models.PositiveIntegerField("Đơn giá")
    dang_ban = models.BooleanField("Đang bán", default=True)

    class Meta:
        verbose_name = verbose_name_plural = "Dịch vụ"

    def __str__(self):
        return self.ten


class SuDungDichVu(models.Model):
    dat_phong = models.ForeignKey(DatPhong, on_delete=models.CASCADE, related_name="su_dung_dich_vu")
    dich_vu = models.ForeignKey(DichVu, on_delete=models.PROTECT, verbose_name="Dịch vụ")
    so_luong = models.PositiveSmallIntegerField("Số lượng", default=1)
    gia = models.PositiveIntegerField("Giá lúc dùng")
    luc = models.DateTimeField(auto_now_add=True)

    @property
    def thanh_tien(self):
        return self.gia * self.so_luong


class HoaDon(models.Model):
    dat_phong = models.OneToOneField(DatPhong, on_delete=models.PROTECT, related_name="hoa_don")
    tien_phong = models.PositiveBigIntegerField("Tiền phòng")
    tien_dich_vu = models.PositiveBigIntegerField("Tiền dịch vụ")
    tong = models.PositiveBigIntegerField("Tổng cộng")
    lap_luc = models.DateTimeField("Lập lúc", auto_now_add=True)
    nguoi_lap = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        verbose_name = verbose_name_plural = "Hóa đơn"
        permissions = [("xem_bao_cao", "Xem báo cáo doanh thu")]

    def __str__(self):
        return f"Hóa đơn #{self.pk}"
