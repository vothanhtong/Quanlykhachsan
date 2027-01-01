from django.urls import path, re_path

from . import views

urlpatterns = [
    path("", views.so_do_phong, name="so_do_phong"),
    path("phong/<int:pk>/don-xong/", views.don_xong, name="don_xong"),
    path("dat-phong/", views.dat_phong_ds, name="dat_phong_ds"),
    path("dat-phong/moi/", views.dat_phong_moi, name="dat_phong_moi"),
    path("dat-phong/<int:pk>/", views.dat_phong_chi_tiet, name="dat_phong_chi_tiet"),
    re_path(
        r"^dat-phong/(?P<pk>\d+)/(?P<hanh_dong>check-in|check-out|huy|dich-vu)/$",
        views.dat_phong_hanh_dong, name="dat_phong_hanh_dong",
    ),
    path("dat-phong/<int:pk>/dich-vu/<int:sd_pk>/xoa/", views.xoa_dich_vu, name="xoa_dich_vu"),
    path("khach-hang/", views.khach_hang_ds, name="khach_hang_ds"),
    path("khach-hang/<int:pk>/", views.khach_hang_chi_tiet, name="khach_hang_chi_tiet"),
    path("khach-hang/<int:pk>/sua/", views.khach_hang_sua, name="khach_hang_sua"),
    path("hoa-don/<int:pk>/", views.hoa_don, name="hoa_don"),
    path("bao-cao/", views.bao_cao, name="bao_cao"),
    path("bao-cao/csv/", views.bao_cao_csv, name="bao_cao_csv"),
]
