from django import forms

from django.utils import timezone

from .models import DichVu


class BootstrapForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css


def _o_ngay():
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


_NGAY_SAI = {"invalid": "Ngày không hợp lệ. Hãy chọn ngày trong lịch, hoặc nhập theo dạng năm-tháng-ngày."}
_DEN_TRUOC_TU = "Ngày “đến” phải bằng hoặc sau ngày “từ”. Hãy đổi một trong hai ngày."


class TimPhongForm(BootstrapForm):
    ngay_nhan = forms.DateField(label="Ngày nhận", widget=_o_ngay())
    ngay_tra = forms.DateField(label="Ngày trả", widget=_o_ngay())

    def clean(self):
        data = super().clean()
        nhan, tra = data.get("ngay_nhan"), data.get("ngay_tra")
        if nhan and nhan < timezone.localdate():
            self.add_error("ngay_nhan", "Ngày nhận không được ở quá khứ.")
        if nhan and tra and tra <= nhan:
            raise forms.ValidationError("Ngày trả phải sau ngày nhận.")
        return data


class KhachForm(BootstrapForm):
    ho_ten = forms.CharField(label="Họ tên", max_length=150)
    sdt = forms.RegexField(
        label="Số điện thoại", regex=r"^\+?\d{9,14}$",
        error_messages={"invalid": "Số điện thoại chỉ gồm 9 đến 14 chữ số."},
    )
    so_giay_to = forms.CharField(label="Số giấy tờ", max_length=30, required=False)
    ghi_chu = forms.CharField(label="Ghi chú", required=False, widget=forms.Textarea(attrs={"rows": 2}))


class SuaKhachForm(KhachForm):
    """Sửa thông tin khách: các ô giống lúc đặt phòng, bỏ ghi chú (ghi chú thuộc về đơn)."""

    ghi_chu = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sdt"].help_text = "Từ 9 đến 14 chữ số, viết liền, không có dấu cách."


class LocDonForm(BootstrapForm):
    """Ô tìm và khoảng ngày nhận ở trang Đơn đặt. Mọi ô đều có thể bỏ trống."""

    q = forms.CharField(
        label="Tìm đơn", max_length=100, required=False,
        error_messages={"max_length": "Từ khóa dài quá. Hãy rút gọn dưới 100 ký tự."},
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "#12, tên khách, SĐT hoặc số phòng"}),
    )
    tu_ngay = forms.DateField(label="Ngày nhận từ", required=False, widget=_o_ngay(), error_messages=_NGAY_SAI)
    den_ngay = forms.DateField(label="Đến ngày", required=False, widget=_o_ngay(), error_messages=_NGAY_SAI)

    def clean(self):
        data = super().clean()
        tu, den = data.get("tu_ngay"), data.get("den_ngay")
        if tu and den and den < tu:
            self.add_error("den_ngay", _DEN_TRUOC_TU)
        return data


class KhoangNgayForm(BootstrapForm):
    """Khoảng ngày xem doanh thu. Tối đa 366 ngày để biểu đồ theo ngày còn đọc được."""

    TOI_DA = 366
    tu_ngay = forms.DateField(label="Từ ngày", widget=_o_ngay(), error_messages=_NGAY_SAI)
    den_ngay = forms.DateField(label="Đến ngày", widget=_o_ngay(), error_messages=_NGAY_SAI)

    @classmethod
    def tu_tham_so(cls, tham_so):
        """Tạo form từ tham số trên đường dẫn. Ô bỏ trống lấy mặc định: từ ngày 1 của tháng này đến hôm nay."""
        hom_nay = timezone.localdate()
        return cls({
            "tu_ngay": tham_so.get("tu_ngay") or hom_nay.replace(day=1).isoformat(),
            "den_ngay": tham_so.get("den_ngay") or hom_nay.isoformat(),
        })

    def clean(self):
        data = super().clean()
        tu, den = data.get("tu_ngay"), data.get("den_ngay")
        if tu and den:
            so_ngay = (den - tu).days + 1
            if den < tu:
                self.add_error("den_ngay", _DEN_TRUOC_TU)
            elif so_ngay > self.TOI_DA:
                self.add_error("den_ngay", f"Mỗi lần xem tối đa {self.TOI_DA} ngày, bạn đang chọn {so_ngay} ngày. Hãy thu hẹp khoảng ngày.")
        return data


class DichVuForm(BootstrapForm):
    dich_vu = forms.ModelChoiceField(label="Dịch vụ", queryset=DichVu.objects.filter(dang_ban=True))
    so_luong = forms.IntegerField(label="Số lượng", min_value=1, max_value=999, initial=1)
