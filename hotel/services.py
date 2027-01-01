"""Nghiệp vụ khách sạn. Quy tắc đặt ở đây, views.py chỉ nhận yêu cầu và trả giao diện."""
import re
from datetime import date, datetime, time, timedelta

from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce, TruncDate
from django.utils import timezone

from .models import ChiTietDatPhong, DatPhong, HoaDon, KhachHang, Phong, SuDungDichVu

TT = DatPhong.TrangThai
DA_LUU_TRU = [TT.DANG_O, TT.DA_TRA]  # đơn khách đã thực sự đến ở


class LoiNghiepVu(Exception):
    """Lỗi do vi phạm quy tắc, nội dung được hiển thị cho người dùng."""


def _bo_dau_ngan_cach(chuoi):
    """Bỏ dấu cách, dấu chấm, gạch ngang người dùng gõ trong số: "0901 234.567" -> "0901234567"."""
    return re.sub(r"[\s.\-]", "", chuoi)


def _la_so(chuoi):
    """Chỉ gồm chữ số 0-9. Không dùng riêng isdigit(): "²".isdigit() là True nhưng int("²") báo lỗi."""
    return chuoi.isascii() and chuoi.isdigit()


def phong_trong(ngay_nhan, ngay_tra):
    """Phòng không có đơn nào trùng khoảng ngày.

    Hai khoảng trùng nhau khi: nhận mới < trả cũ VÀ trả mới > nhận cũ.
    Khách cũ trả và khách mới nhận trong cùng một ngày thì không trùng.
    Nếu nhận phòng từ hôm nay trở về trước, loại thêm phòng đang có khách ở quá hạn chưa trả.
    """
    hom_nay = timezone.localdate()
    dieu_kien = Q(
        dat_phong__trang_thai__in=[TT.DA_DAT, TT.DANG_O],
        dat_phong__ngay_nhan__lt=ngay_tra,
        dat_phong__ngay_tra__gt=ngay_nhan,
    )
    if ngay_nhan <= hom_nay:
        dieu_kien |= Q(dat_phong__trang_thai=TT.DANG_O, dat_phong__ngay_tra__lt=hom_nay)
    ban = ChiTietDatPhong.objects.filter(dieu_kien).values("phong_id")
    return (
        Phong.objects.exclude(tinh_trang=Phong.TinhTrang.BAO_TRI)
        .exclude(pk__in=ban)
        .select_related("loai")
    )


def lich_phong(tu_ngay, so_ngay=14):
    """Dữ liệu vẽ lịch phòng. Mỗi ngày chia 2 nửa cột: thanh bắt đầu và kết thúc ở giữa ngày,
    nên khách trả và khách nhận cùng ngày không đè lên nhau."""
    hom_nay = timezone.localdate()
    den_ngay = tu_ngay + timedelta(days=so_ngay)
    dang_o_ids = set(
        ChiTietDatPhong.objects.filter(dat_phong__trang_thai=TT.DANG_O).values_list(
            "phong_id", flat=True
        )
    )
    theo_phong = {}
    for ct in ChiTietDatPhong.objects.filter(
        Q(dat_phong__ngay_tra__gte=tu_ngay) | Q(dat_phong__trang_thai=TT.DANG_O),
        dat_phong__trang_thai__in=[TT.DA_DAT, TT.DANG_O],
        dat_phong__ngay_nhan__lt=den_ngay,
    ).select_related("dat_phong__khach"):
        theo_phong.setdefault(ct.phong_id, []).append(ct.dat_phong)

    hang = []
    for phong in Phong.objects.select_related("loai"):
        thanh, dem_ban = [], set()
        co_khach = phong.pk in dang_o_ids
        for don in theo_phong.get(phong.pk, []):
            dang_o = don.trang_thai == TT.DANG_O
            qua_han = dang_o and don.ngay_tra < hom_nay
            ngay_tra = hom_nay if qua_han else don.ngay_tra
            i, j = (don.ngay_nhan - tu_ngay).days, (ngay_tra - tu_ngay).days
            dem_ban.update(range(i, j))
            if qua_han:
                dem_ban.add((hom_nay - tu_ngay).days)
            if j >= 0:
                thanh.append({
                    "don": don, "qua_han": qua_han,
                    "dau": max(2 * i + 2, 1), "cuoi": min(2 * j + 2, 2 * so_ngay + 1),
                })
        o = []
        for i in range(so_ngay):
            ngay = tu_ngay + timedelta(days=i)
            o.append({
                "ngay": ngay, "hom_sau": ngay + timedelta(days=1), "cot": 2 * i + 1,
                "dat_duoc": ngay >= hom_nay and i not in dem_ban
                and phong.tinh_trang != Phong.TinhTrang.BAO_TRI,
            })
        hang.append({"phong": phong, "thanh": thanh, "o": o, "co_khach": co_khach})
    return hang


@transaction.atomic
def tao_dat_phong(*, ho_ten, sdt, so_giay_to, ngay_nhan, ngay_tra, phong_ids, ghi_chu=""):
    if ngay_tra <= ngay_nhan:
        raise LoiNghiepVu("Ngày trả phải sau ngày nhận.")
    if ngay_nhan < timezone.localdate():
        raise LoiNghiepVu("Ngày nhận không được ở quá khứ.")
    phong_ids = set(phong_ids)
    if not phong_ids:
        raise LoiNghiepVu("Hãy chọn ít nhất một phòng.")

    # Khóa các phòng đang chọn để hai lễ tân không đặt trùng cùng lúc (có tác dụng trên MySQL).
    list(Phong.objects.select_for_update().filter(pk__in=phong_ids).order_by("pk"))
    phongs = list(phong_trong(ngay_nhan, ngay_tra).filter(pk__in=phong_ids))
    if len(phongs) != len(phong_ids):
        raise LoiNghiepVu("Có phòng vừa được người khác đặt. Hãy tìm lại phòng trống.")

    # Số điện thoại đã có thì dùng lại khách cũ; bổ sung số giấy tờ nếu hồ sơ cũ còn trống.
    khach, created = KhachHang.objects.get_or_create(
        sdt=sdt, defaults={"ho_ten": ho_ten, "so_giay_to": so_giay_to}
    )
    if not created and not khach.so_giay_to and so_giay_to:
        khach.so_giay_to = so_giay_to
        khach.save(update_fields=["so_giay_to"])
    don = DatPhong.objects.create(
        khach=khach, ngay_nhan=ngay_nhan, ngay_tra=ngay_tra, ghi_chu=ghi_chu
    )
    ChiTietDatPhong.objects.bulk_create(
        ChiTietDatPhong(dat_phong=don, phong=p, gia=p.loai.gia_dem) for p in phongs
    )
    return don


@transaction.atomic
def hoan_thanh_don_phong(pk):
    phong = Phong.objects.select_for_update().filter(pk=pk).first()
    if phong is None:
        raise LoiNghiepVu("Không tìm thấy phòng.")
    if phong.tinh_trang != Phong.TinhTrang.DANG_DON:
        raise LoiNghiepVu("Chỉ đánh dấu đã dọn với phòng đang dọn.")
    phong.tinh_trang = Phong.TinhTrang.SAN_SANG
    phong.save(update_fields=["tinh_trang"])
    return phong


def _khoa_don(pk, trang_thai, thong_bao):
    don = DatPhong.objects.select_for_update().get(pk=pk)
    if don.trang_thai != trang_thai:
        raise LoiNghiepVu(thong_bao)
    return don


@transaction.atomic
def check_in(pk):
    don = _khoa_don(pk, TT.DA_DAT, "Chỉ check-in được đơn đang ở trạng thái Đã đặt.")
    hom_nay = timezone.localdate()
    if hom_nay < don.ngay_nhan:
        raise LoiNghiepVu("Chưa tới ngày nhận phòng.")
    if hom_nay >= don.ngay_tra:
        raise LoiNghiepVu("Đơn đã quá ngày trả, không thể check-in.")
    chi_tiets = list(don.chi_tiet.select_related("phong"))
    if not chi_tiets:
        raise LoiNghiepVu("Đơn đặt phòng không có phòng nào.")
    for ct in chi_tiets:
        if ct.phong.tinh_trang != Phong.TinhTrang.SAN_SANG:
            raise LoiNghiepVu(f"Phòng {ct.phong} chưa sẵn sàng.")
    phong_ids = [ct.phong_id for ct in chi_tiets]
    co_khach = (
        ChiTietDatPhong.objects.filter(phong_id__in=phong_ids, dat_phong__trang_thai=TT.DANG_O)
        .select_related("phong")
        .first()
    )
    if co_khach:
        raise LoiNghiepVu(f"Phòng {co_khach.phong} vẫn còn khách chưa trả.")
    don.trang_thai = TT.DANG_O
    don.save(update_fields=["trang_thai"])


@transaction.atomic
def huy(pk):
    don = _khoa_don(pk, TT.DA_DAT, "Chỉ hủy được đơn chưa check-in.")
    don.trang_thai = TT.DA_HUY
    don.save(update_fields=["trang_thai"])


@transaction.atomic
def them_dich_vu(pk, dich_vu, so_luong):
    if not dich_vu.dang_ban:
        raise LoiNghiepVu("Dịch vụ này hiện ngừng bán.")
    if not isinstance(so_luong, int) or isinstance(so_luong, bool) or not (1 <= so_luong <= 999):
        raise LoiNghiepVu("Số lượng dịch vụ phải từ 1 đến 999.")
    don = _khoa_don(pk, TT.DANG_O, "Chỉ thêm dịch vụ khi khách đang ở.")
    return SuDungDichVu.objects.create(
        dat_phong=don, dich_vu=dich_vu, so_luong=so_luong, gia=dich_vu.gia
    )


@transaction.atomic
def xoa_dich_vu(don_pk, su_dung_pk):
    don = _khoa_don(don_pk, TT.DANG_O, "Chỉ xóa dịch vụ khi khách đang ở.")
    sd = SuDungDichVu.objects.filter(pk=su_dung_pk, dat_phong=don).first()
    if sd is None:
        raise LoiNghiepVu("Không tìm thấy dịch vụ cần xóa trong đơn này.")
    sd.delete()


@transaction.atomic
def check_out(pk, nguoi_lap):
    """Lập hóa đơn, trả phòng và chuyển phòng sang Đang dọn. Tính theo số đêm đã đặt."""
    don = _khoa_don(pk, TT.DANG_O, "Chỉ check-out được đơn đang ở.")
    hoa_don = HoaDon.objects.create(
        dat_phong=don,
        tien_phong=don.tien_phong,
        tien_dich_vu=don.tien_dich_vu,
        tong=don.tong_tien,
        nguoi_lap=nguoi_lap,
    )
    don.trang_thai = TT.DA_TRA
    don.save(update_fields=["trang_thai"])
    Phong.objects.filter(chi_tiet__dat_phong=don).exclude(
        tinh_trang=Phong.TinhTrang.BAO_TRI
    ).update(tinh_trang=Phong.TinhTrang.DANG_DON)
    return hoa_don


def tim_khach_hang(tu_khoa=""):
    """Tìm khách theo một phần họ tên hoặc số điện thoại. Bỏ trống thì lấy tất cả.

    Mỗi khách kèm so_lan_o (số đơn Đang ở/Đã trả) và tong_tien (tổng hóa đơn của các đơn đó).
    Đơn hủy và đơn chưa đến không được tính.
    """
    khach = KhachHang.objects.annotate(
        so_lan_o=Count("datphong", filter=Q(datphong__trang_thai__in=DA_LUU_TRU), distinct=True),
        tong_tien=Coalesce(
            Sum("datphong__hoa_don__tong", filter=Q(datphong__trang_thai__in=DA_LUU_TRU)), 0
        ),
    )
    tu_khoa = tu_khoa.strip()
    if tu_khoa:
        dieu_kien = Q(ho_ten__icontains=tu_khoa)
        so = _bo_dau_ngan_cach(tu_khoa)
        if so:
            dieu_kien |= Q(sdt__contains=so)
        khach = khach.filter(dieu_kien)
    return khach.order_by("-pk")  # khách mới nhất lên đầu


def lich_su_luu_tru(khach):
    """Mọi đơn của một khách (ngày nhận mới nhất trước), số lần đã ở và tổng tiền theo hóa đơn."""
    dons = list(
        khach.datphong_set.select_related("hoa_don")
        .prefetch_related("chi_tiet__phong")
        .order_by("-ngay_nhan", "-pk")
    )
    tong_tien = HoaDon.objects.filter(
        dat_phong__khach=khach, dat_phong__trang_thai__in=DA_LUU_TRU
    ).aggregate(t=Sum("tong"))["t"]
    return {
        "dons": dons,
        "so_lan_o": sum(d.trang_thai in DA_LUU_TRU for d in dons),
        "tong_tien": tong_tien or 0,
    }


@transaction.atomic
def sua_khach_hang(pk, *, ho_ten, sdt, so_giay_to):
    """Sửa thông tin khách. Số điện thoại không được trùng với khách khác."""
    khach = KhachHang.objects.select_for_update().get(pk=pk)
    trung = KhachHang.objects.exclude(pk=pk).filter(sdt=sdt).first()
    if trung:
        raise LoiNghiepVu(
            f"Số {sdt} đang là của khách {trung.ho_ten}. Hãy kiểm tra lại số, hoặc mở hồ sơ khách đó."
        )
    khach.ho_ten, khach.sdt, khach.so_giay_to = ho_ten, sdt, so_giay_to
    try:
        # Hai người cùng lưu một số vào cùng lúc: cơ sở dữ liệu chặn bằng ràng buộc unique.
        with transaction.atomic():
            khach.save(update_fields=["ho_ten", "sdt", "so_giay_to"])
    except IntegrityError:
        raise LoiNghiepVu(f"Số {sdt} vừa được lưu cho khách khác. Hãy kiểm tra lại số.") from None
    return khach


def loc_don_dat(*, tu_khoa="", tu_ngay=None, den_ngay=None, trang_thai=""):
    """Lọc đơn đặt. Các điều kiện kết hợp với nhau (VÀ); mỗi đơn chỉ ra một dòng.

    tu_khoa: "#12" chỉ tìm đúng đơn số 12. Chữ: một phần tên khách hoặc đúng số phòng.
    Số (bỏ qua dấu cách, dấu chấm): thêm mã đơn và một phần số điện thoại.
    tu_ngay, den_ngay: khoảng ngày nhận, tính cả hai đầu; bỏ trống đầu nào thì không giới hạn đầu đó.
    trang_thai: mã trạng thái; giá trị lạ thì bỏ qua.
    """
    don = (
        DatPhong.objects.select_related("khach").prefetch_related("chi_tiet__phong")
        .order_by("-tao_luc", "-pk")  # đơn tạo gần nhất lên đầu
    )
    if trang_thai in TT.values:
        don = don.filter(trang_thai=trang_thai)
    if tu_ngay:
        don = don.filter(ngay_nhan__gte=tu_ngay)
    if den_ngay:
        don = don.filter(ngay_nhan__lte=den_ngay)

    tu_khoa = tu_khoa.strip()
    if tu_khoa.startswith("#"):
        ma = tu_khoa[1:].strip()
        return don.filter(pk=int(ma)) if _la_so(ma) else don.none()
    if tu_khoa:
        # Tìm theo phòng bằng truy vấn con. Nếu nối thẳng sang bảng chi tiết (chi_tiet__phong__...),
        # đơn có 2 phòng sẽ thành 2 dòng trong kết quả.
        co_phong = ChiTietDatPhong.objects.filter(phong__so_phong__iexact=tu_khoa).values("dat_phong_id")
        dieu_kien = Q(khach__ho_ten__icontains=tu_khoa) | Q(pk__in=co_phong)
        so = _bo_dau_ngan_cach(tu_khoa)
        if _la_so(so):
            # Số quá lớn so với cột mã đơn thì Django tự trả về rỗng, không báo lỗi.
            dieu_kien |= Q(khach__sdt__contains=so) | Q(pk=int(so))
        don = don.filter(dieu_kien)
    return don


def doanh_thu_theo_ngay(tu_ngay, den_ngay):
    """Doanh thu từng ngày từ tu_ngay đến den_ngay (tính cả hai đầu).

    Doanh thu tính vào ngày lập hóa đơn (ngày check-out) theo giờ Việt Nam. Ngày không có hóa đơn
    vẫn có mặt với số 0 để trục thời gian liền mạch. Trả về {"cac_ngay": [...], "tong": {...}}.
    """
    bo_loc = {"lap_luc__lte": timezone.make_aware(datetime.combine(den_ngay, time.max))}
    if tu_ngay > date.min:
        bo_loc["lap_luc__gte"] = timezone.make_aware(datetime.combine(tu_ngay, time.min))
    theo_ngay = {
        r["ngay"]: r
        for r in HoaDon.objects.filter(**bo_loc)
        .annotate(ngay=TruncDate("lap_luc"))  # TruncDate đổi sang giờ Việt Nam (TIME_ZONE) rồi mới cắt lấy ngày
        .values("ngay")
        .annotate(so_hd=Count("id"), tien_phong=Sum("tien_phong"), tien_dich_vu=Sum("tien_dich_vu"), tong=Sum("tong"))
    }
    so_khong = {"so_hd": 0, "tien_phong": 0, "tien_dich_vu": 0, "tong": 0}
    cac_ngay = []
    for i in range((den_ngay - tu_ngay).days + 1):
        ngay = tu_ngay + timedelta(days=i)
        r = theo_ngay.get(ngay, so_khong)
        cac_ngay.append({"ngay": ngay, **{k: r[k] for k in so_khong}})
    return {"cac_ngay": cac_ngay, "tong": {k: sum(d[k] for d in cac_ngay) for k in so_khong}}
