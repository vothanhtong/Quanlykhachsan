from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("tai-khoan/", include("django.contrib.auth.urls")),  # đăng nhập, đăng xuất
    path("", include("hotel.urls")),
]
