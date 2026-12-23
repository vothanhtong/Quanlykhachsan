// Tính tạm tính khi chọn phòng. Số tiền chính thức do máy chủ tính lại.
const form = document.querySelector("#form-dat");
if (form) {
  const dem = Number(form.dataset.dem);
  const tinh = () => {
    const chon = [...form.querySelectorAll("input[name=phong]:checked")];
    const tong = chon.reduce((t, o) => t + Number(o.dataset.gia), 0) * dem;
    form.querySelector("#so-phong").textContent = chon.length
      ? "Phòng " + chon.map((o) => o.dataset.so).join(", ")
      : "Chưa chọn phòng";
    form.querySelector("#tam-tinh").textContent = tong.toLocaleString("vi-VN") + " đ";
  };
  form.addEventListener("change", tinh);
  tinh();
}
