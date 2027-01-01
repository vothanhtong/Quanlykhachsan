// Vẽ biểu đồ doanh thu theo ngày bằng Chart.js cục bộ.
// Số liệu do máy chủ đưa vào thẻ <script id="du-lieu-bieu-do" type="application/json"> (json_script của Django).
(() => {
  const nguon = document.getElementById("du-lieu-bieu-do");
  const canvas = document.getElementById("bieu-do-doanh-thu");
  if (!nguon || !canvas) return;

  const hienLoi = () => {
    if (canvas.parentElement) canvas.parentElement.hidden = true;
    const hopLoi = document.getElementById("bieu-do-loi");
    const bang = document.getElementById("bang-so-lieu");
    if (hopLoi) hopLoi.hidden = false;
    if (bang) bang.open = true;
  };

  // Nếu không tải được Chart.js cục bộ: báo rõ và mở sẵn bảng số liệu.
  if (typeof Chart === "undefined") {
    hienLoi();
    return;
  }

  let d;
  try {
    d = JSON.parse(nguon.textContent);
  } catch (_err) {
    hienLoi();
    return;
  }

  if (!d || !Array.isArray(d.nhan) || !Array.isArray(d.phong) || !Array.isArray(d.dich_vu)) {
    hienLoi();
    return;
  }

  const css = getComputedStyle(document.documentElement);
  const mau = (ten, duPhong) => css.getPropertyValue(ten).trim() || duPhong;
  const vnd = (so) => Number(so || 0).toLocaleString("vi-VN") + " đ";
  const gon = new Intl.NumberFormat("vi-VN", { notation: "compact", maximumFractionDigits: 1 });
  const giamChuyenDong = Boolean(
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );

  const mauPhong = mau("--bd-phong", "#0f6a5c");
  const mauPhongHover = mau("--bien-dam", "#09443b");
  const mauDichVu = mau("--bd-dich-vu", "#c85a17");
  const mauDichVuHover = "#a54810";
  const mauMat = mau("--mat", "#fffdf9");
  const mauMuc = mau("--muc", "#1b2825");
  const mauMucNhat = mau("--muc-nhat", "#4f5d58");
  const mauVien = mau("--vien", "#ddd5c7");
  const mauVo = mau("--vo", "#11322c");
  const mauVoChu = mau("--vo-chu", "#d6e5e0");

  Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
  Chart.defaults.font.size = 12;
  Chart.defaults.color = mauMucNhat;

  // Chỉ phần trên cùng (khác 0) của mỗi cột được bo tròn 4px; chân cột luôn vuông.
  const laPhanTren = (ctx) => {
    const cac = ctx.chart.data.datasets;
    for (let k = cac.length - 1; k >= 0; k--) {
      if (cac[k].data[ctx.dataIndex] > 0) return k === ctx.datasetIndex;
    }
    return false;
  };
  const boTron = (ctx) => (laPhanTren(ctx) ? { topLeft: 4, topRight: 4 } : 0);

  try {
    new Chart(canvas, {
      type: "bar",
      data: {
        labels: d.nhan,
        datasets: [
          {
            label: "Tiền phòng",
            data: d.phong,
            backgroundColor: mauPhong,
            hoverBackgroundColor: mauPhongHover,
            borderRadius: boTron,
          },
          {
            label: "Dịch vụ",
            data: d.dich_vu,
            backgroundColor: mauDichVu,
            hoverBackgroundColor: mauDichVuHover,
            borderRadius: boTron,
            // Khe 2px màu nền thẻ giúp tách rõ phần dịch vụ và phần tiền phòng.
            borderColor: mauMat,
            borderSkipped: false,
            borderWidth: (ctx) => (ctx.raw > 0 ? { bottom: 2 } : 0),
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: giamChuyenDong ? false : { duration: 220 },
        datasets: { bar: { maxBarThickness: 28, categoryPercentage: 0.72 } },
        // Rê chuột hoặc chạm vào cột của một ngày: hiển thị đầy đủ cả tiền phòng và dịch vụ.
        interaction: { mode: "index", intersect: false },
        scales: {
          x: {
            stacked: true,
            grid: { display: false },
            border: { color: mauVien },
            ticks: { maxRotation: 0, autoSkipPadding: 10, color: mauMucNhat },
          },
          y: {
            stacked: true,
            beginAtZero: true,
            border: { display: false },
            grid: { color: mauVien, lineWidth: 1 },
            ticks: {
              color: mauMucNhat,
              padding: 8,
              callback: (v) => gon.format(v),
            },
          },
        },
        plugins: {
          legend: {
            position: "top",
            align: "start",
            labels: {
              boxWidth: 12,
              boxHeight: 12,
              borderRadius: 3,
              useBorderRadius: true,
              padding: 16,
              color: mauMuc,
              font: { weight: "600", size: 12.5 },
            },
          },
          tooltip: {
            backgroundColor: mauVo,
            titleColor: "#ffffff",
            bodyColor: "#ffffff",
            footerColor: mauVoChu,
            borderColor: mauVien,
            borderWidth: 0,
            cornerRadius: 8,
            padding: 12,
            titleMarginBottom: 6,
            footerMarginTop: 8,
            usePointStyle: true,
            callbacks: {
              title: (muc) => `Ngày ${d.ngay[muc[0].dataIndex]}`,
              label: (muc) => ` ${muc.dataset.label}: ${vnd(muc.raw)}`,
              labelPointStyle: () => ({ pointStyle: "rectRounded", rotation: 0 }),
              labelColor: (muc) => ({
                borderColor: muc.dataset.backgroundColor,
                backgroundColor: muc.dataset.backgroundColor,
                borderWidth: 0,
              }),
              footer: (muc) => {
                const i = muc[0].dataIndex;
                const tong = Number(d.phong[i] || 0) + Number(d.dich_vu[i] || 0);
                const soHd = Number((d.so_hd && d.so_hd[i]) || 0);
                return `Tổng: ${vnd(tong)} (${soHd} hóa đơn)`;
              },
            },
          },
        },
      },
    });
  } catch (_err) {
    hienLoi();
  }
})();
