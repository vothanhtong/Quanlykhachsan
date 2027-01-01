// Tính tạm tính khi chọn phòng. Số tiền chính thức do máy chủ tính lại khi lưu đơn.
const form = document.querySelector("#form-dat");
if (form) {
  const dem = Number(form.dataset.dem) || 0;
  const elSoPhong = form.querySelector("#so-phong");
  const elTamTinh = form.querySelector("#tam-tinh");
  const elChiTiet = form.querySelector("#chi-tiet-gia");

  const tinh = () => {
    const chon = [...form.querySelectorAll("input[name=phong]:checked")];
    const motDem = chon.reduce((t, o) => t + Number(o.dataset.gia || 0), 0);
    const tong = motDem * dem;

    if (elSoPhong) {
      elSoPhong.textContent = chon.length
        ? "Phòng " + chon.map((o) => o.dataset.so).join(", ")
        : "Chưa chọn phòng";
    }
    if (elTamTinh) {
      elTamTinh.textContent = tong.toLocaleString("vi-VN") + " đ";
    }
    if (elChiTiet) {
      elChiTiet.textContent = chon.length
        ? `${chon.length} phòng, ${dem} đêm (${motDem.toLocaleString("vi-VN")} đ/đêm). Hệ thống xác nhận lại tổng tiền khi lưu.`
        : "Chọn ít nhất 1 phòng để tính tiền.";
    }
  };

  form.addEventListener("change", tinh);
  tinh();
}
