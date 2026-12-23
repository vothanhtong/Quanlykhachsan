// Vẽ biểu đồ doanh thu theo ngày bằng Chart.js.
// Số liệu do máy chủ đưa vào thẻ <script id="du-lieu-bieu-do" type="application/json"> (json_script của Django).
(() => {
  const nguon = document.getElementById("du-lieu-bieu-do");
  const canvas = document.getElementById("bieu-do-doanh-thu");
  if (!nguon || !canvas) return;

  // Không tải được Chart.js (mất mạng, CDN bị chặn): báo lại và mở sẵn bảng số liệu.
  if (typeof Chart === "undefined") {
    canvas.parentElement.hidden = true;
    document.getElementById("bieu-do-loi").hidden = false;
    document.getElementById("bang-so-lieu").open = true;
    return;
  }

  const d = JSON.parse(nguon.textContent);
  const css = getComputedStyle(document.documentElement);
  const mau = (ten) => css.getPropertyValue(ten).trim(); // màu lấy từ biến :root trong giao_dien.css
  const vnd = (so) => so.toLocaleString("vi-VN") + " đ";
  const gon = new Intl.NumberFormat("vi-VN", { notation: "compact", maximumFractionDigits: 1 }); // 1500000 -> "1,5 Tr"

  Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
  Chart.defaults.color = mau("--muc-nhat");

  // Chỉ phần trên cùng (khác 0) của mỗi cột được bo tròn 4px; chân cột luôn vuông.
  const laPhanTren = (ctx) => {
    const cac = ctx.chart.data.datasets;
    for (let k = cac.length - 1; k >= 0; k--) {
      if (cac[k].data[ctx.dataIndex] > 0) return k === ctx.datasetIndex;
    }
    return false;
  };
  const boTron = (ctx) => (laPhanTren(ctx) ? { topLeft: 4, topRight: 4 } : 0);

  new Chart(canvas, {
    type: "bar",
    data: {
      labels: d.nhan,
      datasets: [
        { label: "Tiền phòng", data: d.phong, backgroundColor: mau("--bd-phong"), borderRadius: boTron },
        {
          label: "Dịch vụ", data: d.dich_vu, backgroundColor: mau("--bd-dich-vu"), borderRadius: boTron,
          // Khe 2px màu nền ngăn cách phần dịch vụ với phần tiền phòng bên dưới.
          borderColor: mau("--mat"), borderSkipped: false,
          borderWidth: (ctx) => (ctx.raw > 0 ? { bottom: 2 } : 0),
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 300 },
      datasets: { bar: { maxBarThickness: 24 } },
      // Rê chuột hoặc chạm vào bất kỳ đâu trong cột của một ngày: hiện số của cả hai phần.
      interaction: { mode: "index", intersect: false },
      scales: {
        x: { stacked: true, grid: { display: false }, ticks: { maxRotation: 0, autoSkipPadding: 8 } },
        y: {
          stacked: true, beginAtZero: true, border: { display: false },
          grid: { color: mau("--vien"), lineWidth: 1 },
          ticks: { callback: (v) => gon.format(v) },
        },
      },
      plugins: {
        legend: {
          position: "top", align: "start",
          labels: { boxWidth: 12, boxHeight: 12, color: mau("--muc") },
        },
        tooltip: {
          usePointStyle: true,
          callbacks: {
            title: (muc) => d.ngay[muc[0].dataIndex],
            label: (muc) => ` ${vnd(muc.raw)}  ${muc.dataset.label}`,
            labelPointStyle: () => ({ pointStyle: "line", rotation: 0 }),
            labelColor: (muc) => ({ borderColor: muc.dataset.backgroundColor, backgroundColor: muc.dataset.backgroundColor, borderWidth: 3 }),
            footer: (muc) => {
              const i = muc[0].dataIndex;
              return `Tổng ${vnd(d.phong[i] + d.dich_vu[i])} · ${d.so_hd[i]} hóa đơn`;
            },
          },
        },
      },
    },
  });
})();
