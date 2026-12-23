"""Chạy: python manage.py test"""
from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import services
from .models import DatPhong, DichVu, HoaDon, LoaiPhong, Phong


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
