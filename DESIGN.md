# DESIGN.md: Hệ thống thiết kế Quản lý Khách sạn

> **Design Read:** Reading this as: local hotel front-desk management web app (PMS) for receptionists and hotel managers, in a warm Boutique Hospitality style, dial **ENERGY 2 / RHYTHM 2 / MOTION 1**.

## 1. Dials & Identity

- **ENERGY 2 (Balanced):** Warm, hospitable boutique presence (deep spruce-emerald shell, warm limestone-cream canvas, restrained warm brass-amber accents) that stays calm and legible across 8 to 12 hour front-desk shifts.
- **RHYTHM 2 (Consistent with deliberate hierarchy breaks):** Shared shell, card, and typographic grammar across all operational screens, with deliberate layout shifts between primary workspaces (14-day room timeline, data tables, revenue chart) and secondary support rails (KPI strips, sticky booking summary, arrivals/departures columns).
- **MOTION 1 (Hover and focus states only):** Fast 150ms color and border feedback for immediate desk speed; zero entrance choreography, zero looping animations, and full `prefers-reduced-motion: reduce` suppression.
- **Theme (R-21):** Fixed Light mode. Front-desk terminals operate under bright lobby lighting for long shifts and print paper invoices directly from the browser (`@media print` renders pure white `#FFFFFF` with crisp black ink).
- **Brand & Identity Motif (R-23):** Keep the existing product text `Khách sạn` paired with a minimal geometric arch-and-key inline SVG mark (`aria-hidden="true" focusable="false"`). Do not invent a fictional hotel brand name, statistics, testimonials, or decorative stock images.
- **Local-Only / Offline Constraint:** 100% vendored assets under `hotel/static/hotel/vendor/` (Bootstrap 5.3.3, Be Vietnam Pro, Chart.js 4.6.3). **CRITICAL for all templates:** never include external `http://` or `https://` URLs anywhere in HTML, CSS, or JS, and **omit `xmlns="http://www.w3.org/2000/svg"` on inline `<svg>` tags** (HTML5 does not need it, and `test_f01_tai_nguyen_local_va_khong_cdn` strictly forbids `https?://` in rendered HTML).
- **Copywriting Rule (R-02):** Never use em dashes in UI copy. Use commas, periods, colons, or parentheses instead. Keep Vietnamese copy direct, operational, and factual.

## 2. Written Reasons for Major Decisions (R-31)

- **Warm cream/stone canvas (`#F5F2EB`) + ivory surfaces (`#FFFDF9`):** Softens glare during long front-desk shifts compared to sterile `#FFFFFF`/`#EEF` clinical grids while keeping clear separation between page background and interactive panels.
- **Deep spruce-emerald shell (`#11322C`) + emerald primary (`#0E5A4E`):** Anchors the navigation rail with boutique hospitality authority and gives primary desk actions (book, check-in, check-out, save) unmistakable visual priority at 8.10:1 contrast.
- **Warm brass-amber accent (`#F0BD52` / `#B4690E`):** Reserved strictly for three purposeful jobs: the active sidebar destination marker, housekeeping/cleaning status controls, and keyboard focus rings, so the accent never turns into wallpaper.
- **Be Vietnam Pro typography + `tabular-nums` (`.so`):** Vendored locally with full Vietnamese diacritic fidelity; tabular numerals prevent column jitter on prices, room numbers, dates, and invoice totals.
- **Compact operational density (`--density 7`):** Front-desk staff scan 14 days of rooms, arrival lists, and folio lines at once; compact padding (`1.25rem` panel padding, `36px` timeline bars) maximizes data density without crowding touch targets.
- **Grouped sidebar with mobile labeled drawer:** Separating `"Lễ tân"` (room calendar, bookings, new booking) from `"Quản lý"` (guests, revenue, admin catalog) matches daily desk roles; on `< 960px`, collapsing into a sticky bar with a labeled `"Menu"` toggle (plus Escape close and focus return) keeps content visible and meets 44px touch targets.
- **Non-pill functional badges (`border-radius: 5px`):** Distinct rectangular-soft status badges avoid AI pill-spam (R-11) and use paired text plus high-contrast backgrounds so room and booking states never rely on hue alone.
- **14-day room timeline bars with subtle left edge marker:** Colorblind-safe separation between reserved (`DA_DAT`, porcelain blue), occupied (`DANG_O`, deep emerald), overdue (`qua-han`, terracotta crimson), and cleaning (`DANG_DON`, warm amber), paired with clear text labels and a warm champagne today column highlight.
- **Flat secondary panels + selective elevation shadow:** Primary cards (`.tam`) use a subtle shadow (`--bong-nhe`) to lift content off the stone canvas; filter bars and nested elements stay flat (`.tam-phang`) to avoid nested-box clutter.
- **Split hospitality login layout:** Frames the sign-in form as the single focal point on warm stone while giving staff an honest, factual summary of the local system's three real workflows on desktop and collapsing cleanly above the fold on mobile.

## 3. Verified WCAG AA Color Token Table (R-25)

All pairings were verified using the WCAG 2.x relative luminance formula (`>= 4.5:1` normal text, `>= 3.0:1` UI components/non-text).

| Token / Usage | Foreground | Background | Ratio | Threshold | Status |
|---|---|---|---|---|---|
| Body ink on canvas (`--muc` / `--nen`) | `#1B2825` | `#F5F2EB` | 13.64:1 | 4.5:1 | PASS |
| Body ink on ivory card (`--muc` / `--mat`) | `#1B2825` | `#FFFDF9` | 15.01:1 | 4.5:1 | PASS |
| Body ink on subtle surface (`--muc` / `--nen-phu`) | `#1B2825` | `#ECE7DD` | 12.38:1 | 4.5:1 | PASS |
| Muted ink on card (`--muc-nhat` / `--mat`) | `#4F5D58` | `#FFFDF9` | 6.80:1 | 4.5:1 | PASS |
| Muted ink on canvas (`--muc-nhat` / `--nen`) | `#4F5D58` | `#F5F2EB` | 6.18:1 | 4.5:1 | PASS |
| Muted ink on subtle (`--muc-nhat` / `--nen-phu`) | `#4F5D58` | `#ECE7DD` | 5.61:1 | 4.5:1 | PASS |
| Primary button / Occupied bar (`#FFFFFF` / `--bien`) | `#FFFFFF` | `#0E5A4E` | 8.10:1 | 4.5:1 | PASS |
| Primary button hover (`#FFFFFF` / `--bien-dam`) | `#FFFFFF` | `#09443B` | 11.04:1 | 4.5:1 | PASS |
| Primary link on card (`--bien` / `--mat`) | `#0E5A4E` | `#FFFDF9` | 7.98:1 | 4.5:1 | PASS |
| Primary link on canvas (`--bien` / `--nen`) | `#0E5A4E` | `#F5F2EB` | 7.25:1 | 4.5:1 | PASS |
| Selected card text (`--bien-dam` / `--bien-nhat`) | `#09443B` | `#E6F2EE` | 9.62:1 | 4.5:1 | PASS |
| Sidebar link (`--vo-chu` / `--vo`) | `#D6E5E0` | `#11322C` | 10.65:1 | 4.5:1 | PASS |
| Sidebar group label (`--vo-chu-nhat` / `--vo`) | `#9BBDB3` | `#11322C` | 6.81:1 | 4.5:1 | PASS |
| Sidebar active link (`--vo` / `--mat`) | `#11322C` | `#FFFDF9` | 13.63:1 | 4.5:1 | PASS |
| Sidebar amber focus/accent (`--nang` / `--vo`) | `#F2C057` | `#11322C` | 8.21:1 | 3.0:1 | PASS |
| Light focus ring on card (`--vong-focus` / `--mat`) | `#B4690E` | `#FFFDF9` | 4.16:1 | 3.0:1 | PASS |
| Light focus ring on canvas (`--vong-focus` / `--nen`) | `#B4690E` | `#F5F2EB` | 3.78:1 | 3.0:1 | PASS |
| Input/control border (`--vien-nhap` / `--mat`) | `#7D7466` | `#FFFDF9` | 4.53:1 | 3.0:1 | PASS |
| Reserved badge/bar (`--troi-chu` / `--troi`) | `#123955` | `#D7E7F4` | 9.54:1 | 4.5:1 | PASS |
| Cleaning badge/button (`--nang-chu` / `--nang`) | `#2B1D00` | `#F0BD52` | 9.47:1 | 4.5:1 | PASS |
| Cleaning soft badge (`--nang-chu-nhat` / `--nang-nhat`) | `#6E4500` | `#FDF2D6` | 7.50:1 | 4.5:1 | PASS |
| Overdue / Danger solid (`#FFFFFF` / `--do`) | `#FFFFFF` | `#B42E24` | 6.26:1 | 4.5:1 | PASS |
| Danger outline button (`--do` / `--mat`) | `#B42E24` | `#FFFDF9` | 6.16:1 | 4.5:1 | PASS |
| Cancelled badge / Danger alert (`--do-chu` / `--do-nhat`) | `#8A1F17` | `#FCECEB` | 8.01:1 | 4.5:1 | PASS |
| Success alert / Ready badge (`--xanh-chu` / `--xanh-nhat`) | `#0D4A3A` | `#E7F4EE` | 9.03:1 | 4.5:1 | PASS |
| Info alert (`--troi-chu` / `--troi-nhat`) | `#123955` | `#EBF3FA` | 10.75:1 | 4.5:1 | PASS |
| Completed badge (`--muc` / `--trang-thai-xam`) | `#1B2825` | `#EAE5DC` | 12.16:1 | 4.5:1 | PASS |
| Today cell ink (`--muc` / `--hom-nay-o`) | `#1B2825` | `#F8F3E6` | 13.77:1 | 4.5:1 | PASS |
| Chart room revenue bar (`--bd-phong` / `--mat`) | `#0F6A5C` | `#FFFDF9` | 6.39:1 | 3.0:1 | PASS |
| Chart service revenue bar (`--bd-dich-vu` / `--mat`) | `#C85A17` | `#FFFDF9` | 4.19:1 | 3.0:1 | PASS |

## 4. Shared CSS Class & Component Contract (`giao_dien.css`)

Both `@ui-rooms` and `@ui-records` should compose screens using these tokens and classes from `hotel/static/hotel/giao_dien.css` without adding inline style hacks or external CSS.

### 4.1 Page Structure & Headers
- `.dau`: Page header bar (`flex-wrap`, `justify-content: space-between`, `align-items: flex-end`). Put `<div><h1>...</h1><p class="phu-de">...</p></div>` on the left (`.phu-de` optional) and `.hanh-dong` button group on the right.
- `.hanh-dong`: Flex-wrap toolbar container (`gap: .5rem`).
- `.tam`: Primary warm ivory card surface (`background: var(--mat)`, `border: 1px solid var(--vien)`, `border-radius: var(--bo-goc)`, subtle `--bong-nhe` shadow).
- `.tam-phang`: Flat ivory surface without shadow (ideal for filter bars, search panels, and secondary groupings to prevent shadow clutter).
- `.tam-nho`: Tighter card padding (`1rem 1.25rem`).
- `.tieu-de-muc`: Section header row inside a `.tam` card (flex space-between for `h2` + optional count/action).
- `.hai-cot`: Two equal columns (`gap: 1.25rem`), stacks cleanly to 1 column at `<= 639px`.
- `.dat`: Primary workspace + `320px` sticky right aside (`.tong-ket`), stacks cleanly at `<= 959px`.

### 4.2 KPI / Operational Summary Strip
- `.tom-tat`: Responsive KPI strip (`display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: .75rem;`).
- Inside each `<li>`: `<strong>` renders the large tabular figure (`1.5rem`, `font-weight: 700`) and `<span class="nhan-chi-so">` (or plain text) renders the quiet label beneath it.
- Optional semantic item modifiers on `<li>`:
  - `.tom-tat-chinh`: subtle emerald top highlight for primary revenue / active occupancy metric.
  - `.tom-tat-canh-bao`: subtle amber top highlight when cleaning count or pending action > 0.
  - `.tom-tat-nguy`: subtle terracotta top highlight when overdue items exist.

### 4.3 Buttons & Controls
- `.btn-primary`: Deep emerald primary CTA (`#0E5A4E`, hover `#09443B`).
- `.btn-vien`: Warm ivory outlined secondary button (`#7D7466` border, warm sand hover).
- `.btn-outline-danger`: Destructive secondary action (cancel booking, delete service line).
- `.btn-sm`: Compact desktop button; automatically grows to `min-height: 44px` on `<= 959px` (tablet and mobile) for R-03 touch targets.
- `.btn-nhe`: Subtle low-emphasis inline button/link on ivory backgrounds.
- All native interactive elements inherit `cursor: pointer` from the base layer (R-39) and `:focus-visible` ring (R-32).

### 4.4 Status Badges (`.nhan`)
- Base: `<span class="nhan ...">Label</span>` (`border-radius: 5px`, `font-weight: 600`, `font-size: .8125rem`).
- Modifiers:
  - `.DA_DAT`: porcelain blue (`#D7E7F4` / `#123955`)
  - `.DANG_O`: deep emerald (`#0E5A4E` / `#FFFFFF`)
  - `.DA_TRA`: warm stone (`#EAE5DC` / `#1B2825`)
  - `.DA_HUY`: soft terracotta (`#FCECEB` / `#8A1F17`)
  - `.qua-han`: solid terracotta (`#B42E24` / `#FFFFFF`)
  - `.dang-don`: warm amber (`#F0BD52` / `#2B1D00`)
  - `.dang-don-nhat`: soft warm amber (`#FDF2D6` / `#6E4500`)
  - `.san-sang`: soft emerald (`#E7F4EE` / `#0D4A3A`)
  - `.bao-tri`: warm stone bordered (`#EAE5DC` / `#4F5D58`)

### 4.5 Filter Bars, Status Tabs & Pagination
- `.bo-loc`: Filter/search panel wrapper (combine with `.tam-phang mb-3`).
- `.loc`: Horizontal status tab bar (`display: flex; flex-wrap: wrap; gap: .375rem;`); active tab uses `[aria-current="true"]` (deep spruce fill, white text); mobile tap targets `>= 44px`.
- `.goi-y-ngay`: Compact row of quick date-range preset links (`gap: .375rem`) for `bao_cao.html` if desired.
- `.phan-trang`: Accessible pagination nav (`display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; margin-top: 1rem;`) with `min-height: 44px` controls on mobile.

### 4.6 Tables, Empty & Error States
- `.bang-boc`: Table card wrapper (`background: var(--mat); border: 1px solid var(--vien); border-radius: var(--bo-goc); box-shadow: var(--bong-nhe); overflow: hidden;`) containing `.table-responsive` so borders and scroll behavior stay clean. (Using `.tam.table-responsive` also stays supported.)
- `.table`: Warm stone header background (`#F3EEE4`), crisp row hover (`#F8F4EC`), `.so` for tabular numerals, `.table-hoa-don` optional modifier for itemized billing/invoice tables with strong `tfoot` total bar.
- `.trang-thai-trong`: Clean empty state container (inside a card or `<td colspan>`): clear primary sentence + next action hint/link, never bare `"Không có dữ liệu"`.
- `.loi-bieu-mau` / `.errorlist`: Inline field error list in `--do-chu` (`#8A1F17`) with subtle top spacing.

### 4.7 Room Calendar (`so_do_phong.html`)
- `.lich` > `.lich-trong`: Isolated horizontal scroll container (`overflow-x: auto`) with sticky `.cot-phong` room column (`188px` desktop, `132px` mobile).
- `.hang`, `.hang.ngay`, `.luoi`, `.o`, `.o.nay`, `.dau-ngay`, `.dau-ngay.nay`: 28-column 14-day half-day grid preserved intact for Django grid-column placement.
- `.thanh.DA_DAT`, `.thanh.DANG_O`, `.thanh.qua-han`: 36px booking bars with subtle left border cue and smooth hover/focus states.
- `.cot-phong button`: Warm amber cleaning completion button (`Đã dọn xong`), guaranteed `>= 44px` tap target on mobile.
- `.bao-tri`: Warm stone diagonal hatch for maintenance rooms.
- `.chu-giai`: Horizontal legend bar with `.chu-giai-mau` swatches and concise desk instruction.
- `.ds`: Arrivals/departures list inside `.hai-cot > section.tam`, with `.ds-thong-tin` (`min-width: 0`) and `.ds-thao-tac` (`flex-shrink: 0`) so long names never crush buttons.

### 4.8 Booking Flow, Guest Profile & Invoice
- `.chon-phong`: Responsive room card grid (`minmax(184px, 1fr)`); `label` cards highlight cleanly on `:has(:checked)` with emerald border and `--bien-nhat` tint.
- `.tong-ket`: Sticky right summary panel (`top: 1.5rem`) with top emerald accent border (`3px solid var(--bien)`), `.dong-tom-tat` key-value lines, and bold `.tien` total.
- `.thong-tin-luoi`: Clean `<dl>` metadata grid (`display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: .75rem 1.25rem;`) for booking/guest details without nested boxes.
- `.hoa-don`: Centered printable invoice sheet (`max-width: 760px`), `.hoa-don-dau` header strip, `.hoa-don-meta` metadata block. Under `@media print`, prints spotless black-on-white without sidebar, buttons (`.khong-in`), or shadows.

### 4.9 Charts & Revenue Breakdown (`bao_cao.html` + `bieu_do.js`)
- `bieu_do.js` reads CSS custom properties from `:root`:
  - `--bd-phong`: `#0F6A5C` (room revenue, deep emerald-teal)
  - `--bd-dich-vu`: `#C85A17` (service revenue, burnt terracotta-amber, colorblind-safe pair with `--bd-phong`)
  - `--muc`: `#1B2825` (legend/tooltip primary ink)
  - `--muc-nhat`: `#4F5D58` (axis tick ink)
  - `--vien`: `#DDD5C7` (subtle horizontal gridlines)
  - `--mat`: `#FFFDF9` (stacked bar separator gap)
- `.bieu-do`: Chart canvas container (`height: 340px` desktop, `260px` mobile).
- `.thanh-nen` > `.cot-tien`: Horizontal revenue comparison bar inside monthly breakdown table (`.cot-tien` also works standalone).
- `.chi-tiet-bang`: Styled `<details>` disclosure block for the accessible daily data table below the chart.

### 4.10 Critical Test Invariants to Preserve
- `base.html`: `<a href="/khach-hang/" aria-current="page">Khách hàng</a>` must match regex `href="/khach-hang/"\s+aria-current="page">Khách hàng<` (do not insert attributes between `href` and `aria-current`, and do not insert tags around the label text).
- All templates: zero `http://` or `https://` strings anywhere (including inline `<svg>` attributes).
- `bao_cao.html`: preserve `id="du-lieu-bieu-do"`, `hotel/vendor/chartjs/chart.umd.min.js`, CSV query URL, monthly link query URLs, and exact empty message `"Chưa có hóa đơn trong khoảng này"`.
- `khach_hang_ds.html`: preserve `"Chưa có khách nào"`, `"Không tìm thấy khách khớp"`, and `?q=...&trang=...` pagination links.
- `dat_phong_ds.html`: preserve `"Chưa có đơn nào"`, `"Tìm thấy ... đơn"`, `"Bộ lọc chưa hợp lệ"`, `"Không có đơn nào khớp bộ lọc"`, and filter-preserving status/pagination links.
- `so_do_phong.html`: preserve `aria-label="Phòng {{ h.phong.so_phong }} đã dọn xong"`, `"Có khách"`, and `tu` hidden input in cleaning form.
- `hoa_don.html` & `_bang_tien.html`: never render `/xoa/` or `>Xóa<` on invoices (`DA_TRA`).
