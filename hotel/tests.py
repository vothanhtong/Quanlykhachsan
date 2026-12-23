"""Chạy: python manage.py test"""
import csv
import io
import re
from datetime import date, datetime, timedelta
from io import StringIO

from django.core.management import call_command
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import services
from .forms import KhoangNgayForm, LocDonForm
from .models import ChiTietDatPhong, DatPhong, DichVu, HoaDon, KhachHang, LoaiPhong, Phong


class KhachSanTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        with override_settings(DEBUG=True):  # Django tắt DEBUG khi test
            call_command("tao_du_lieu_mau", stdout=StringIO())
        cls.hom_nay = timezone.localdate()
        cls.p201 = Phong.objects.get(so_phong="201")

    def dat(self, tu=0, den=2, phong=None, sdt="0900000001"):
        return services.tao_dat_phong(
            ho_ten="Khách Thử", sdt=sdt, so_giay_to="",
            ngay_nhan=self.hom_nay + timedelta(days=tu), ngay_tra=self.hom_nay + timedelta(days=den),
            phong_ids=[(phong or self.p201).pk],
        )

    def test_khong_cho_dat_trung(self):
        self.dat(2, 5)
        for tu, den in [(2, 5), (1, 3), (4, 6), (3, 4), (1, 7)]:
            with self.subTest(tu=tu, den=den), self.assertRaises(services.LoiNghiepVu):
                self.dat(tu, den)

    def test_dat_noi_tiep_duoc(self):
        self.dat(2, 5)
        self.dat(5, 6)
        self.dat(1, 2)
        self.assertEqual(DatPhong.objects.count(), 3)

    def test_huy_thi_phong_trong_lai(self):
        services.huy(self.dat().pk)
        self.dat()

    def test_ngay_sai(self):
        for tu, den in [(-1, 1), (2, 2), (3, 1)]:
            with self.subTest(tu=tu, den=den), self.assertRaises(services.LoiNghiepVu):
                self.dat(tu, den)

    def test_gia_giu_nguyen_khi_doi_bang_gia(self):
        don = self.dat()
        LoaiPhong.objects.update(gia_dem=1)
        self.assertEqual(DatPhong.objects.get(pk=don.pk).tien_phong, 1_000_000)

    def test_khong_check_in_som_hoac_phong_chua_don(self):
        with self.assertRaises(services.LoiNghiepVu):
            services.check_in(self.dat(1, 2).pk)
        don = self.dat(0, 1)
        Phong.objects.update(tinh_trang=Phong.TinhTrang.DANG_DON)
        with self.assertRaises(services.LoiNghiepVu):
            services.check_in(don.pk)

    def test_toan_bo_quy_trinh_qua_web(self):
        self.client.force_login(User.objects.get(username="letan"))
        r = self.client.post(reverse("dat_phong_moi"), {
            "ngay_nhan": self.hom_nay.isoformat(),
            "ngay_tra": (self.hom_nay + timedelta(days=2)).isoformat(),
            "phong": [self.p201.pk], "ho_ten": "Khách Web", "sdt": "0900000002",
        })
        don = DatPhong.objects.get()
        self.assertRedirects(r, reverse("dat_phong_chi_tiet", args=[don.pk]))
        self.client.post(reverse("dat_phong_hanh_dong", args=[don.pk, "check-in"]))
        nuoc = DichVu.objects.get(ten="Nước suối")
        self.client.post(reverse("dat_phong_hanh_dong", args=[don.pk, "dich-vu"]), {"dich_vu": nuoc.pk, "so_luong": 3})
        self.assertContains(self.client.get(reverse("so_do_phong")), "Khách Web")
        r = self.client.post(reverse("dat_phong_hanh_dong", args=[don.pk, "check-out"]), follow=True)
        self.assertContains(r, "1.030.000")
        self.assertEqual(HoaDon.objects.get().tong, 2 * 500_000 + 3 * 10_000)
        self.p201.refresh_from_db()
        self.assertEqual(self.p201.tinh_trang, Phong.TinhTrang.DANG_DON)
        self.client.post(reverse("dat_phong_hanh_dong", args=[don.pk, "check-out"]))
        self.assertEqual(HoaDon.objects.count(), 1)
        self.assertEqual(self.client.get(reverse("dat_phong_ds")).status_code, 200)

    def test_phan_quyen_bao_cao(self):
        url = reverse("bao_cao")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(User.objects.get(username="letan"))
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(User.objects.get(username="quanly"))
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get("/admin/hotel/phong/").status_code, 200)

    def test_lich_phong(self):
        don = self.dat(0, 2)
        self.dat(2, 4, sdt="0900000003")
        hang = next(h for h in services.lich_phong(self.hom_nay) if h["phong"] == self.p201)
        self.assertEqual([(t["dau"], t["cuoi"]) for t in hang["thanh"]], [(2, 6), (6, 10)])
        self.assertEqual([o["dat_duoc"] for o in hang["o"][:5]], [False] * 4 + [True])
        # Khách ở quá hạn: thanh kéo tới hôm nay và báo quá hạn
        DatPhong.objects.filter(pk=don.pk).update(
            trang_thai="DANG_O", ngay_nhan=self.hom_nay - timedelta(days=5), ngay_tra=self.hom_nay - timedelta(days=2)
        )
        hang = next(h for h in services.lich_phong(self.hom_nay - timedelta(days=1)) if h["phong"] == self.p201)
        self.assertTrue(hang["thanh"][0]["qua_han"])
        self.assertEqual((hang["thanh"][0]["dau"], hang["thanh"][0]["cuoi"]), (1, 4))

    def test_trang_lich_va_chon_san_phong(self):
        self.client.force_login(User.objects.get(username="letan"))
        for tu in ["", "sai", "0001-01-01", "9999-12-31", "2027-02-01"]:
            with self.subTest(tu=tu):
                self.assertEqual(self.client.get(reverse("so_do_phong"), {"tu": tu}).status_code, 200)
        r = self.client.get(reverse("dat_phong_moi"), {
            "ngay_nhan": self.hom_nay.isoformat(),
            "ngay_tra": (self.hom_nay + timedelta(days=1)).isoformat(), "phong": self.p201.pk,
        })
        self.assertEqual(r.context["da_chon"], [self.p201.pk])
        self.assertContains(r, "checked", count=1)

    # --- Mục 1: Khách hàng ---

    def test_tim_khach_hang(self):
        lan = KhachHang.objects.create(ho_ten="Trần Thị Lan", sdt="0901234567")
        KhachHang.objects.create(ho_ten="Lê Văn Bình", sdt="0988777666")
        # Đúng: một phần tên (khác hoa/thường), có khoảng trắng thừa, một phần số, số có dấu cách hoặc dấu chấm
        for tu_khoa in ["thị lan", "  Trần ", "1234", "0901 234 567", "0901.234"]:
            with self.subTest(tu_khoa=tu_khoa):
                self.assertEqual(list(services.tim_khach_hang(tu_khoa)), [lan])
        # Sai: không khớp ai
        for tu_khoa in ["Không có ai", "0999", "-"]:
            with self.subTest(tu_khoa=tu_khoa):
                self.assertFalse(services.tim_khach_hang(tu_khoa).exists())
        self.assertEqual(services.tim_khach_hang("").count(), 2)

    def test_lich_su_va_hai_con_so(self):
        p101, p102 = Phong.objects.get(so_phong="101"), Phong.objects.get(so_phong="102")
        da_tra = self.dat(0, 2)  # phòng 201, 2 đêm, 2 suất ăn sáng, rồi trả phòng
        services.check_in(da_tra.pk)
        services.them_dich_vu(da_tra.pk, DichVu.objects.get(ten="Ăn sáng"), 2)
        hoa_don = services.check_out(da_tra.pk, User.objects.get(username="letan"))
        services.huy(self.dat(3, 4).pk)  # đơn hủy: hiện nhưng không tính
        self.dat(5, 7, phong=p101)  # đơn chưa đến: không tính
        dang_o = self.dat(0, 1, phong=p101)  # đang ở: tính
        services.check_in(dang_o.pk)
        self.dat(0, 3, phong=p102, sdt="0900000009")  # khách khác: không lẫn vào

        ls = services.lich_su_luu_tru(da_tra.khach)
        self.assertEqual(len(ls["dons"]), 4)
        self.assertEqual(ls["dons"][0].ngay_nhan, self.hom_nay + timedelta(days=5))  # mới nhất trước
        self.assertIn(DatPhong.TrangThai.DA_HUY, [d.trang_thai for d in ls["dons"]])
        self.assertEqual(ls["so_lan_o"], 2)
        self.assertEqual(ls["tong_tien"], 2 * 500_000 + 2 * 60_000)
        self.assertEqual(ls["tong_tien"], hoa_don.tong)
        # Danh sách tính ra cùng con số với trang hồ sơ
        k = services.tim_khach_hang(da_tra.khach.sdt).get()
        self.assertEqual((k.so_lan_o, k.tong_tien), (2, hoa_don.tong))
        khac = services.tim_khach_hang("0900000009").get()
        self.assertEqual((khac.so_lan_o, khac.tong_tien), (0, 0))

    def test_sua_khach_hang(self):
        an = KhachHang.objects.create(ho_ten="Nguyễn An", sdt="0911000001")
        binh = KhachHang.objects.create(ho_ten="Lê Bình", sdt="0911000002")
        # Đúng: giữ số cũ của chính mình
        services.sua_khach_hang(an.pk, ho_ten="Nguyễn Văn An", sdt="0911000001", so_giay_to="079")
        an.refresh_from_db()
        self.assertEqual((an.ho_ten, an.so_giay_to), ("Nguyễn Văn An", "079"))
        # Đúng: đổi sang số chưa ai dùng
        services.sua_khach_hang(an.pk, ho_ten=an.ho_ten, sdt="0911000009", so_giay_to="")
        # Sai: trùng số của khách khác, báo tên khách đó và không lưu gì
        with self.assertRaisesMessage(services.LoiNghiepVu, "đang là của khách Lê Bình"):
            services.sua_khach_hang(an.pk, ho_ten="Tên Mới", sdt=binh.sdt, so_giay_to="")
        an.refresh_from_db()
        self.assertEqual((an.ho_ten, an.sdt), ("Nguyễn Văn An", "0911000009"))

    def test_trang_danh_sach_khach(self):
        url = reverse("khach_hang_ds")
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")  # chưa đăng nhập
        self.client.force_login(User.objects.get(username="letan"))
        r = self.client.get(url)
        self.assertContains(r, "Chưa có khách nào")
        self.assertRegex(r.content.decode(), r'href="/khach-hang/"\s+aria-current="page">Khách hàng<')

        KhachHang.objects.bulk_create(KhachHang(ho_ten=f"Khach {i:02d}", sdt=f"0911{i:06d}") for i in range(25))
        self.assertEqual(len(self.client.get(url).context["khachs"]), 20)
        r = self.client.get(url, {"q": "Khach", "trang": 2})
        self.assertEqual(len(r.context["khachs"]), 5)
        self.assertRegex(r.content.decode(), r'href="\?q=Khach&(amp;)?trang=1"')  # chuyển trang giữ từ khóa
        for trang in ["abc", "999", "-1"]:  # số trang sai: không lỗi
            with self.subTest(trang=trang):
                self.assertEqual(self.client.get(url, {"trang": trang}).status_code, 200)
        self.assertContains(self.client.get(url, {"q": "khong-co-ai"}), "Không tìm thấy khách khớp")

    def test_trang_ho_so_va_sua_khach(self):
        don = self.dat()
        khach = don.khach
        ho_so = reverse("khach_hang_chi_tiet", args=[khach.pk])
        sua = reverse("khach_hang_sua", args=[khach.pk])
        self.assertEqual(self.client.get(ho_so).status_code, 302)  # chưa đăng nhập
        self.assertEqual(self.client.post(sua, {"ho_ten": "X", "sdt": "0900000099"}).status_code, 302)
        khach.refresh_from_db()
        self.assertEqual(khach.ho_ten, "Khách Thử")

        self.client.force_login(User.objects.get(username="letan"))
        self.assertContains(self.client.get(ho_so), reverse("dat_phong_chi_tiet", args=[don.pk]))
        self.assertContains(self.client.get(reverse("dat_phong_chi_tiet", args=[don.pk])), ho_so)
        for sai in ["khach_hang_chi_tiet", "khach_hang_sua"]:
            with self.subTest(trang=sai):
                self.assertEqual(self.client.get(reverse(sai, args=[9999])).status_code, 404)
        self.assertContains(self.client.get(sua), 'value="0900000001"')  # form điền sẵn thông tin cũ

        # Đúng: lưu rồi quay về hồ sơ
        r = self.client.post(sua, {"ho_ten": "Khách Đã Sửa", "sdt": "0900000099", "so_giay_to": "079"}, follow=True)
        self.assertRedirects(r, ho_so)
        self.assertContains(r, "Đã lưu thông tin khách.")
        khach.refresh_from_db()
        self.assertEqual((khach.ho_ten, khach.sdt, khach.so_giay_to), ("Khách Đã Sửa", "0900000099", "079"))

        # Sai: trùng số khách khác, số sai định dạng, bỏ trống họ tên -> báo cách sửa, không lưu
        KhachHang.objects.create(ho_ten="Người Khác", sdt="0900000088")
        for du_lieu, loi in [
            ({"ho_ten": "X", "sdt": "0900000088"}, "đang là của khách Người Khác"),
            ({"ho_ten": "X", "sdt": "09-abc"}, "chỉ gồm 9 đến 14 chữ số"),
            ({"ho_ten": "  ", "sdt": "0900000077"}, "Hãy sửa các ô có thông báo đỏ"),
        ]:
            with self.subTest(du_lieu=du_lieu):
                r = self.client.post(sua, du_lieu)
                self.assertEqual(r.status_code, 200)
                self.assertContains(r, loi)
        khach.refresh_from_db()
        self.assertEqual((khach.ho_ten, khach.sdt), ("Khách Đã Sửa", "0900000099"))

        # Sai: gửi không có csrf_token bị từ chối
        c = Client(enforce_csrf_checks=True)
        c.force_login(User.objects.get(username="letan"))
        self.assertEqual(c.post(sua, {"ho_ten": "Y", "sdt": "0900000066"}).status_code, 403)

    # --- Mục 2: Đơn đặt ---

    def tao_don(self, ten, sdt, so_phongs, nhan, tra, trang_thai="DA_DAT"):
        """Tạo đơn thẳng vào cơ sở dữ liệu để chọn được ngày bất kỳ (chỉ dùng làm dữ liệu test)."""
        khach, _ = KhachHang.objects.get_or_create(sdt=sdt, defaults={"ho_ten": ten})
        don = DatPhong.objects.create(khach=khach, ngay_nhan=nhan, ngay_tra=tra, trang_thai=trang_thai)
        ChiTietDatPhong.objects.bulk_create(
            ChiTietDatPhong(dat_phong=don, phong=p, gia=p.loai.gia_dem)
            for p in Phong.objects.filter(so_phong__in=so_phongs)
        )
        return don

    def test_loc_don_tim_kiem(self):
        d = date(2025, 3, 10)
        lan = self.tao_don("Trần Thị Lan", "0901234567", ["201", "202"], d, d + timedelta(days=2))
        binh = self.tao_don("Lê Văn Bình", "0988777666", ["101"], d, d + timedelta(days=1))

        def tim(tu_khoa):
            return list(services.loc_don_dat(tu_khoa=tu_khoa))

        # Đúng
        for tu_khoa, mong_doi in [
            (f"#{lan.pk}", [lan]), (f"# {binh.pk}", [binh]),  # mã đơn
            ("thị lan", [lan]), ("0901 234", [lan]), ("0901.234.567", [lan]),  # tên, số điện thoại
            ("201", [lan]), ("202", [lan]), ("101", [binh]),  # số phòng
        ]:
            with self.subTest(tu_khoa=tu_khoa):
                self.assertEqual(tim(tu_khoa), mong_doi)
        self.assertIn(binh, tim(str(binh.pk)))  # số không có # vẫn khớp mã đơn
        # Sai: không khớp, không lỗi
        for tu_khoa in ["#abc", "#", "#99999", "9" * 30, "#" + "9" * 30, "#²", "²", "Không có ai", "20"]:  # "20" không ra phòng 201
            with self.subTest(tu_khoa=tu_khoa):
                self.assertEqual(tim(tu_khoa), [])
        # Đơn 2 phòng chỉ ra 1 dòng: không lọc, lọc theo tên, lọc theo phòng
        self.assertEqual(services.loc_don_dat().count(), 2)
        self.assertEqual(len(tim("Trần")), 1)
        self.assertEqual(services.loc_don_dat(tu_khoa="Lan").count(), 1)

    def test_loc_don_theo_ngay_va_trang_thai(self):
        d = date(2025, 3, 10)
        a = self.tao_don("Khách A", "0911000001", ["101"], d, d + timedelta(days=1))
        b = self.tao_don("Khách B", "0911000002", ["102"], d + timedelta(days=5), d + timedelta(days=6), "DA_HUY")
        c = self.tao_don("Khách C", "0911000003", ["103"], d + timedelta(days=10), d + timedelta(days=11))

        def loc(**kw):
            return set(services.loc_don_dat(**kw))

        self.assertEqual(loc(tu_ngay=d, den_ngay=d + timedelta(days=5)), {a, b})  # tính cả hai đầu
        self.assertEqual(loc(tu_ngay=d + timedelta(days=5)), {b, c})  # chỉ có "từ"
        self.assertEqual(loc(den_ngay=d + timedelta(days=4)), {a})  # chỉ có "đến"
        self.assertEqual(loc(tu_ngay=d, den_ngay=d + timedelta(days=5), trang_thai="DA_HUY"), {b})
        self.assertEqual(loc(tu_khoa="Khách", trang_thai="DA_DAT", tu_ngay=d + timedelta(days=1)), {c})
        self.assertEqual(loc(trang_thai="KHONG_CO"), {a, b, c})  # trạng thái lạ: bỏ qua
        self.assertEqual(loc(tu_ngay=d + timedelta(days=20)), set())

    def test_form_loc_don(self):
        for du_lieu, loi in [
            ({"tu_ngay": "2025-03-10", "den_ngay": "2025-03-09"}, "Ngày “đến” phải bằng hoặc sau ngày “từ”"),
            ({"tu_ngay": "10/3/2025x"}, "Ngày không hợp lệ"),
            ({"den_ngay": "2025-02-30"}, "Ngày không hợp lệ"),
            ({"q": "x" * 101}, "Từ khóa dài quá"),
        ]:
            with self.subTest(du_lieu=du_lieu):
                form = LocDonForm(du_lieu)
                self.assertFalse(form.is_valid())
                self.assertIn(loi, str(form.errors))
        for du_lieu in [{}, {"tu_ngay": "2025-03-10", "den_ngay": "2025-03-10"}, {"q": "#12", "den_ngay": "2025-03-10"}]:
            with self.subTest(du_lieu=du_lieu):
                self.assertTrue(LocDonForm(du_lieu).is_valid())

    def test_trang_don_dat_loc_va_phan_trang(self):
        url = reverse("dat_phong_ds")
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")  # chưa đăng nhập
        self.client.force_login(User.objects.get(username="letan"))
        self.assertContains(self.client.get(url), "Chưa có đơn nào")

        d = date(2025, 3, 1)
        for i in range(25):
            self.tao_don(f"Khach {i:02d}", f"0911{i:06d}", ["101"], d + timedelta(days=i), d + timedelta(days=i + 1))
        hai_phong = self.tao_don("Hai Phong", "0922000000", ["201", "202"], d, d + timedelta(days=1))
        self.assertEqual(self.client.get(url).content.decode().count(f'href="/dat-phong/{hai_phong.pk}/"'), 1)

        loc = {"q": "Khach", "tu_ngay": "2025-03-01", "trang_thai": "DA_DAT"}
        r = self.client.get(url, {**loc, "trang": 2})
        self.assertEqual(len(r.context["dons"]), 5)
        html = r.content.decode()
        self.assertIn("Tìm thấy 25 đơn", html)
        ve_trang_1 = re.search(r'href="([^"]*trang=1[^"]*)"', html).group(1)  # phân trang giữ bộ lọc
        for phan in ["q=Khach", "tu_ngay=2025-03-01", "trang_thai=DA_DAT"]:
            self.assertIn(phan, ve_trang_1)
        da_huy = re.search(r'href="([^"]*trang_thai=DA_HUY[^"]*)"', html).group(1)  # đổi trạng thái giữ ô tìm, ngày
        self.assertIn("q=Khach", da_huy)
        self.assertIn("tu_ngay=2025-03-01", da_huy)
        self.assertNotIn("trang=", da_huy)  # và quay về trang 1
        tat_ca = re.search(r'href="([^"]*)"[^>]*>Tất cả<', html).group(1)
        self.assertIn("q=Khach", tat_ca)
        self.assertNotIn("trang_thai", tat_ca)

        # Sai: bộ lọc không hợp lệ, không khớp, số trang lạ
        r = self.client.get(url, {"tu_ngay": "2025-03-10", "den_ngay": "2025-03-01"})
        self.assertContains(r, "phải bằng hoặc sau ngày")
        self.assertContains(r, "Bộ lọc chưa hợp lệ")
        self.assertEqual(len(r.context["dons"]), 0)
        self.assertContains(self.client.get(url, {"q": "khong-co-ai"}), "Không có đơn nào khớp bộ lọc")
        for trang in ["abc", "999", "-1"]:
            with self.subTest(trang=trang):
                self.assertEqual(self.client.get(url, {**loc, "trang": trang}).status_code, 200)

    # --- Mục 3: Doanh thu ---

    def tao_hoa_don(self, luc, tien_phong, tien_dich_vu):
        """Hóa đơn lập đúng thời điểm `luc` (giờ Việt Nam), gắn với một đơn đã trả phòng."""
        so = HoaDon.objects.count()
        ngay = timezone.localtime(luc).date()
        don = self.tao_don(f"Khách HĐ {so}", f"0933{so:06d}", ["101"], ngay - timedelta(days=1), ngay, "DA_TRA")
        hd = HoaDon.objects.create(
            dat_phong=don, tien_phong=tien_phong, tien_dich_vu=tien_dich_vu, tong=tien_phong + tien_dich_vu,
            nguoi_lap=User.objects.get(username="quanly"),
        )
        HoaDon.objects.filter(pk=hd.pk).update(lap_luc=luc)  # lap_luc tự điền giờ hiện tại nên phải sửa sau
        return hd

    @staticmethod
    def gio_vn(*so):
        return timezone.make_aware(datetime(*so))  # TIME_ZONE = Asia/Ho_Chi_Minh

    def test_doanh_thu_theo_ngay(self):
        self.tao_hoa_don(self.gio_vn(2025, 3, 29, 10, 0), 500_000, 0)
        self.tao_hoa_don(self.gio_vn(2025, 3, 31, 8, 0), 350_000, 10_000)
        self.tao_hoa_don(self.gio_vn(2025, 3, 31, 23, 30), 1_000_000, 60_000)  # cuối ngày 31/3
        self.tao_hoa_don(self.gio_vn(2025, 4, 1, 0, 30), 900_000, 0)  # = 17:30 ngày 31/3 giờ UTC, phải thuộc 1/4
        self.tao_hoa_don(self.gio_vn(2025, 3, 27, 12, 0), 777, 0)  # ngoài khoảng
        self.tao_hoa_don(self.gio_vn(2025, 4, 2, 9, 0), 888, 0)  # ngoài khoảng

        kq = services.doanh_thu_theo_ngay(date(2025, 3, 28), date(2025, 4, 1))
        self.assertEqual([d["ngay"] for d in kq["cac_ngay"]], [date(2025, 3, 28) + timedelta(days=i) for i in range(5)])
        theo = {d["ngay"]: d for d in kq["cac_ngay"]}
        self.assertEqual(theo[date(2025, 3, 28)], {"ngay": date(2025, 3, 28), "so_hd": 0, "tien_phong": 0, "tien_dich_vu": 0, "tong": 0})
        self.assertEqual((theo[date(2025, 3, 31)]["so_hd"], theo[date(2025, 3, 31)]["tong"]), (2, 1_420_000))
        self.assertEqual((theo[date(2025, 4, 1)]["so_hd"], theo[date(2025, 4, 1)]["tong"]), (1, 900_000))
        self.assertEqual(kq["tong"], {"so_hd": 4, "tien_phong": 2_750_000, "tien_dich_vu": 70_000, "tong": 2_820_000})
        self.assertEqual(services.doanh_thu_theo_ngay(date(2025, 3, 31), date(2025, 3, 31))["tong"]["so_hd"], 2)

    def test_form_khoang_ngay(self):
        for du_lieu, loi in [
            ({"tu_ngay": "2025-03-10", "den_ngay": "2025-03-09"}, "Ngày “đến” phải bằng hoặc sau ngày “từ”"),
            ({"tu_ngay": "2024-01-01", "den_ngay": "2025-01-01"}, "tối đa 366 ngày, bạn đang chọn 367 ngày"),
            ({"tu_ngay": "abc"}, "Ngày không hợp lệ"),
            ({"den_ngay": "2025-13-01"}, "Ngày không hợp lệ"),
        ]:
            with self.subTest(du_lieu=du_lieu):
                form = KhoangNgayForm.tu_tham_so(du_lieu)
                self.assertFalse(form.is_valid())
                self.assertIn(loi, str(form.errors))
        self.assertTrue(KhoangNgayForm.tu_tham_so({"tu_ngay": "2024-01-01", "den_ngay": "2024-12-31"}).is_valid())  # đúng 366 ngày
        for trong in [{}, {"tu_ngay": "", "den_ngay": ""}]:  # bỏ trống: từ ngày 1 tháng này đến hôm nay
            with self.subTest(du_lieu=trong):
                form = KhoangNgayForm.tu_tham_so(trong)
                self.assertTrue(form.is_valid())
                self.assertEqual((form.cleaned_data["tu_ngay"], form.cleaned_data["den_ngay"]), (self.hom_nay.replace(day=1), self.hom_nay))

    def test_trang_doanh_thu(self):
        url, url_csv = reverse("bao_cao"), reverse("bao_cao_csv")
        for u in [url, url_csv]:  # chưa đăng nhập -> trang đăng nhập; lễ tân -> 403
            with self.subTest(url=u):
                self.assertRedirects(self.client.get(u), f"{reverse('login')}?next={u}")
        self.client.force_login(User.objects.get(username="letan"))
        for u in [url, url_csv]:
            with self.subTest(url=u):
                self.assertEqual(self.client.get(u).status_code, 403)

        self.client.force_login(User.objects.get(username="quanly"))
        self.assertContains(self.client.get(url), f'value="{self.hom_nay.replace(day=1).isoformat()}"')  # mặc định
        self.tao_hoa_don(self.gio_vn(2025, 3, 29, 9, 0), 500_000, 0)
        self.tao_hoa_don(self.gio_vn(2025, 3, 31, 23, 30), 1_000_000, 60_000)
        khoang = {"tu_ngay": "2025-03-28", "den_ngay": "2025-04-01"}
        r = self.client.get(url, khoang)
        for chu in ["1.500.000 đ", "60.000 đ", "1.560.000 đ", 'id="du-lieu-bieu-do"', "chart.js@4.6.3", 'integrity="sha384-',
                    f"{url_csv}?tu_ngay=2025-03-28&amp;den_ngay=2025-04-01", "?tu_ngay=2025-03-01&amp;den_ngay=2025-03-31"]:
            with self.subTest(chu=chu):
                self.assertContains(r, chu)
        bd = r.context["bieu_do"]
        self.assertEqual(bd["nhan"], ["28/03", "29/03", "30/03", "31/03", "01/04"])
        self.assertEqual((bd["phong"], bd["dich_vu"], bd["so_hd"]), ([0, 500_000, 0, 1_000_000, 0], [0, 0, 0, 60_000, 0], [0, 1, 0, 1, 0]))

        # Khoảng không có hóa đơn: báo, không tải Chart.js
        r = self.client.get(url, {"tu_ngay": "2025-01-01", "den_ngay": "2025-01-31"})
        self.assertContains(r, "Chưa có hóa đơn trong khoảng này")
        self.assertNotContains(r, "chart.js@")
        # Khoảng sai: báo lỗi, không tính
        r = self.client.get(url, {"tu_ngay": "2025-03-10", "den_ngay": "2025-03-01"})
        self.assertContains(r, "phải bằng hoặc sau ngày")
        self.assertIsNone(r.context["khoang"])

        # CSV
        r = self.client.get(url_csv, khoang)
        self.assertEqual(r["Content-Type"], "text/csv; charset=utf-8")
        self.assertEqual(r["Content-Disposition"], 'attachment; filename="doanh-thu_2025-03-28_2025-04-01.csv"')
        self.assertTrue(r.content.startswith(b"\xef\xbb\xbf"))  # BOM UTF-8
        dong = list(csv.reader(io.StringIO(r.content.decode("utf-8-sig"))))
        self.assertEqual(dong[0], ["Ngày", "Số hóa đơn", "Tiền phòng", "Tiền dịch vụ", "Tổng"])
        self.assertEqual(len(dong), 1 + 5 + 1)
        self.assertEqual(dong[4], ["2025-03-31", "1", "1000000", "60000", "1060000"])
        self.assertEqual(dong[-1], ["Tổng cộng", "2", "1500000", "60000", "1560000"])
        # CSV với khoảng sai: quay về trang Doanh thu kèm lỗi
        r = self.client.get(url_csv, {"tu_ngay": "2025-03-10", "den_ngay": "2025-03-01"}, follow=True)
        self.assertRedirects(r, f"{url}?tu_ngay=2025-03-10&den_ngay=2025-03-01")
        self.assertContains(r, "phải bằng hoặc sau ngày")
