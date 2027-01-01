import calendar
import csv
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .forms import DichVuForm, KhachForm, KhoangNgayForm, LocDonForm, SuaKhachForm, TimPhongForm
from .models import DatPhong, HoaDon, KhachHang, Phong


def _phan_tich_tu(raw):
    """Phân tích ngày bắt đầu lịch 14 ngày; trả về None nếu sai định dạng hoặc tràn biên date."""
    chuoi = (raw or "").strip()
    if not chuoi:
        return None
    try:
        tu = date.fromisoformat(chuoi)
        _ = (tu - timedelta(days=7), tu + timedelta(days=14))
    except (ValueError, OverflowError):
        return None
    return tu


@login_required
def so_do_phong(request):
    """Lịch phòng 14 ngày và danh sách khách đến, đi."""
    hom_nay = timezone.localdate()
    tu_hop_le = _phan_tich_tu(request.GET.get("tu"))
    tu_tham_so = tu_hop_le.isoformat() if tu_hop_le else ""
    tu = tu_hop_le or (hom_nay - timedelta(days=1))
    cac_ngay = [tu + timedelta(days=i) for i in range(14)]
    truoc, sau = tu - timedelta(days=7), tu + timedelta(days=7)
    hang = services.lich_phong(tu)
    don = DatPhong.objects.select_related("khach").prefetch_related("chi_tiet__phong")
    return render(request, "hotel/so_do_phong.html", {
        "hom_nay": hom_nay, "cac_ngay": cac_ngay, "truoc": truoc, "sau": sau, "hang": hang,
        "tu_tham_so": tu_tham_so,
        "so_dang_o": sum(1 for h in hang if h["co_khach"]),
        "so_can_don": sum(1 for h in hang if h["phong"].tinh_trang == Phong.TinhTrang.DANG_DON),
        "sap_den": don.filter(
            trang_thai=DatPhong.TrangThai.DA_DAT, ngay_nhan__lte=hom_nay, ngay_tra__gt=hom_nay
        ),
        "sap_di": don.filter(trang_thai=DatPhong.TrangThai.DANG_O, ngay_tra__lte=hom_nay),
    })


@login_required
@require_POST
def don_xong(request, pk):
    phong = get_object_or_404(Phong, pk=pk)
    try:
        services.hoan_thanh_don_phong(pk)
    except services.LoiNghiepVu as loi:
        messages.error(request, str(loi))
    else:
        messages.success(request, f"Phòng {phong.so_phong} đã dọn xong.")
    tu = _phan_tich_tu(request.POST.get("tu") or request.GET.get("tu"))
    if tu:
        return redirect(f"{reverse('so_do_phong')}?tu={tu.isoformat()}")
    return redirect("so_do_phong")


@login_required
def dat_phong_moi(request):
    """GET: chọn ngày và xem phòng trống. POST: lưu đơn đặt."""
    hom_nay = timezone.localdate()
    nguon = request.POST if request.method == "POST" else request.GET
    if "ngay_nhan" in nguon:
        tim = TimPhongForm(nguon)
    else:
        tim = TimPhongForm({"ngay_nhan": hom_nay, "ngay_tra": hom_nay + timedelta(days=1)})
    khach = KhachForm(request.POST or None)
    da_chon = [int(i) for i in nguon.getlist("phong") if services._la_so(i)]

    if request.method == "POST" and tim.is_valid() and khach.is_valid():
        ho_ten_nhap = " ".join(khach.cleaned_data["ho_ten"].split())
        try:
            don = services.tao_dat_phong(**tim.cleaned_data, **khach.cleaned_data, phong_ids=da_chon)
        except services.LoiNghiepVu as loi:
            messages.error(request, str(loi))
        else:
            messages.success(request, f"Đã tạo đơn đặt phòng #{don.pk}.")
            ten_luu = " ".join(don.khach.ho_ten.split())
            if ten_luu.casefold() != ho_ten_nhap.casefold():
                messages.info(
                    request,
                    f'Số điện thoại {don.khach.sdt} đã gắn với hồ sơ khách "{don.khach.ho_ten}", đơn được liên kết vào hồ sơ này.',
                )
            return redirect("dat_phong_chi_tiet", pk=don.pk)

    phongs = services.phong_trong(**tim.cleaned_data) if tim.is_valid() else []
    return render(request, "hotel/dat_phong_moi.html", {
        "tim": tim, "khach": khach, "phongs": phongs, "da_chon": da_chon, "hom_nay": hom_nay,
        "so_dem": (tim.cleaned_data["ngay_tra"] - tim.cleaned_data["ngay_nhan"]).days if tim.is_valid() else 0,
    })


@login_required
def dat_phong_ds(request):
    loc = LocDonForm(request.GET)
    trang_thai = request.GET.get("trang_thai", "")
    if trang_thai not in DatPhong.TrangThai.values:
        trang_thai = ""
    if loc.is_valid():
        ket_qua = services.loc_don_dat(
            tu_khoa=loc.cleaned_data["q"], tu_ngay=loc.cleaned_data["tu_ngay"],
            den_ngay=loc.cleaned_data["den_ngay"], trang_thai=trang_thai,
        )
    else:
        ket_qua = DatPhong.objects.none()  # bộ lọc sai thì không lọc bừa, báo lỗi để người dùng sửa
    return render(request, "hotel/dat_phong_ds.html", {
        "dons": Paginator(ket_qua, 20).get_page(request.GET.get("trang")),
        "loc": loc, "trang_thai": trang_thai, "cac_trang_thai": DatPhong.TrangThai.choices,
        "dang_loc": bool(trang_thai) or any(request.GET.get(o) for o in loc.fields),
    })


@login_required
def dat_phong_chi_tiet(request, pk):
    don = get_object_or_404(
        DatPhong.objects.select_related("khach").prefetch_related(
            "chi_tiet__phong__loai", "su_dung_dich_vu__dich_vu"
        ),
        pk=pk,
    )
    hom_nay = timezone.localdate()
    qua_han = don.trang_thai == DatPhong.TrangThai.DANG_O and don.ngay_tra < hom_nay
    return render(request, "hotel/dat_phong_chi_tiet.html", {
        "don": don, "form": DichVuForm(), "hoa_don": HoaDon.objects.filter(dat_phong=don).first(),
        "qua_han": qua_han, "hom_nay": hom_nay,
    })


@login_required
@require_POST
def dat_phong_hanh_dong(request, pk, hanh_dong):
    get_object_or_404(DatPhong, pk=pk)
    try:
        if hanh_dong == "check-in":
            services.check_in(pk)
            messages.success(request, "Đã check-in.")
        elif hanh_dong == "huy":
            services.huy(pk)
            messages.success(request, "Đã hủy đơn.")
        elif hanh_dong == "dich-vu":
            form = DichVuForm(request.POST)
            if form.is_valid():
                services.them_dich_vu(pk, **form.cleaned_data)
                messages.success(request, "Đã thêm dịch vụ.")
            else:
                messages.error(request, "Dịch vụ hoặc số lượng không hợp lệ.")
        elif hanh_dong == "check-out":
            hoa_don = services.check_out(pk, request.user)
            return redirect("hoa_don", pk=hoa_don.pk)
    except services.LoiNghiepVu as loi:
        messages.error(request, str(loi))
    return redirect("dat_phong_chi_tiet", pk=pk)


@login_required
@require_POST
def xoa_dich_vu(request, pk, sd_pk):
    get_object_or_404(DatPhong, pk=pk)
    try:
        services.xoa_dich_vu(pk, sd_pk)
    except services.LoiNghiepVu as loi:
        messages.error(request, str(loi))
    else:
        messages.success(request, "Đã xóa dịch vụ.")
    return redirect("dat_phong_chi_tiet", pk=pk)


@login_required
def khach_hang_ds(request):
    tu_khoa = request.GET.get("q", "").strip()
    # get_page: số trang sai hoặc quá lớn thì tự về trang 1 hoặc trang cuối, không báo lỗi
    khachs = Paginator(services.tim_khach_hang(tu_khoa), 20).get_page(request.GET.get("trang"))
    return render(request, "hotel/khach_hang_ds.html", {"khachs": khachs, "tu_khoa": tu_khoa})


@login_required
def khach_hang_chi_tiet(request, pk):
    khach = get_object_or_404(KhachHang, pk=pk)
    return render(request, "hotel/khach_hang_chi_tiet.html", {
        "khach": khach, **services.lich_su_luu_tru(khach),
    })


@login_required
def khach_hang_sua(request, pk):
    """GET: hiện form với thông tin hiện tại. POST: lưu."""
    khach = get_object_or_404(KhachHang, pk=pk)
    form = SuaKhachForm(request.POST or None, initial={
        "ho_ten": khach.ho_ten, "sdt": khach.sdt, "so_giay_to": khach.so_giay_to,
    })
    if request.method == "POST" and form.is_valid():
        try:
            services.sua_khach_hang(pk, **form.cleaned_data)
        except services.LoiNghiepVu as loi:
            form.add_error("sdt", str(loi))  # quy tắc duy nhất hiện nay là trùng số điện thoại
        else:
            messages.success(request, "Đã lưu thông tin khách.")
            return redirect("khach_hang_chi_tiet", pk=pk)
    return render(request, "hotel/khach_hang_sua.html", {"khach": khach, "form": form})


@login_required
def hoa_don(request, pk):
    hd = get_object_or_404(
        HoaDon.objects.select_related("dat_phong__khach", "nguoi_lap").prefetch_related(
            "dat_phong__chi_tiet__phong__loai",
            "dat_phong__su_dung_dich_vu__dich_vu",
        ),
        pk=pk,
    )
    return render(request, "hotel/hoa_don.html", {"hd": hd, "don": hd.dat_phong})


@login_required
@permission_required("hotel.xem_bao_cao", raise_exception=True)
def bao_cao(request):
    form = KhoangNgayForm.tu_tham_so(request.GET)
    khoang = services.doanh_thu_theo_ngay(**form.cleaned_data) if form.is_valid() else None
    bieu_do = None
    if khoang and khoang["tong"]["so_hd"]:
        # Số liệu cho Chart.js; template đưa sang JavaScript bằng json_script (an toàn, không chèn chuỗi vào mã).
        bieu_do = {
            "nhan": [d["ngay"].strftime("%d/%m") for d in khoang["cac_ngay"]],
            "ngay": [d["ngay"].strftime("%d/%m/%Y") for d in khoang["cac_ngay"]],
            "phong": [d["tien_phong"] for d in khoang["cac_ngay"]],
            "dich_vu": [d["tien_dich_vu"] for d in khoang["cac_ngay"]],
            "so_hd": [d["so_hd"] for d in khoang["cac_ngay"]],
        }
    theo_thang = list(
        HoaDon.objects.annotate(thang=TruncMonth("lap_luc"))
        .values("thang")
        .annotate(so_hd=Count("id"), phong=Sum("tien_phong"), dich_vu=Sum("tien_dich_vu"), doanh_thu=Sum("tong"))
        .order_by("-thang")
    )
    for t in theo_thang:  # bấm vào một tháng để chọn cả tháng đó
        dau = t["thang"].date()
        t["tu"], t["den"] = dau, dau.replace(day=calendar.monthrange(dau.year, dau.month)[1])
    return render(request, "hotel/bao_cao.html", {
        "form": form, "khoang": khoang, "bieu_do": bieu_do,
        "theo_thang": theo_thang, "cao_nhat": max((t["doanh_thu"] for t in theo_thang), default=1) or 1,
    })


@login_required
@permission_required("hotel.xem_bao_cao", raise_exception=True)
def bao_cao_csv(request):
    """Tải số liệu từng ngày của khoảng đang xem. UTF-8 có BOM để Excel hiện đúng tiếng Việt."""
    form = KhoangNgayForm.tu_tham_so(request.GET)
    if not form.is_valid():
        return redirect(f"{reverse('bao_cao')}?{request.GET.urlencode()}")  # quay lại trang Doanh thu để thấy lỗi
    tu, den = form.cleaned_data["tu_ngay"], form.cleaned_data["den_ngay"]
    khoang = services.doanh_thu_theo_ngay(tu, den)
    tra_ve = HttpResponse(content_type="text/csv; charset=utf-8")
    tra_ve["Content-Disposition"] = f'attachment; filename="doanh-thu_{tu.isoformat()}_{den.isoformat()}.csv"'
    tra_ve.write("\ufeff")  # BOM: dấu hiệu UTF-8 ở đầu file, thiếu nó Excel hiện tiếng Việt thành chữ lỗi
    ghi = csv.writer(tra_ve)
    ghi.writerow(["Ngày", "Số hóa đơn", "Tiền phòng", "Tiền dịch vụ", "Tổng"])
    for d in khoang["cac_ngay"]:  # ngày dạng năm-tháng-ngày, tiền là số nguyên: Excel ở vùng nào cũng đọc đúng
        ghi.writerow([d["ngay"].isoformat(), d["so_hd"], d["tien_phong"], d["tien_dich_vu"], d["tong"]])
    t = khoang["tong"]
    ghi.writerow(["Tổng cộng", t["so_hd"], t["tien_phong"], t["tien_dich_vu"], t["tong"]])
    return tra_ve
