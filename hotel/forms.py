from django import forms

from .models import DichVu


class BootstrapForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css


def _o_ngay():
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class TimPhongForm(BootstrapForm):
    ngay_nhan = forms.DateField(label="Ngày nhận", widget=_o_ngay())
    ngay_tra = forms.DateField(label="Ngày trả", widget=_o_ngay())

    def clean(self):
        data = super().clean()
        nhan, tra = data.get("ngay_nhan"), data.get("ngay_tra")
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


class DichVuForm(BootstrapForm):
    dich_vu = forms.ModelChoiceField(label="Dịch vụ", queryset=DichVu.objects.filter(dang_ban=True))
    so_luong = forms.IntegerField(label="Số lượng", min_value=1, max_value=999, initial=1)
