# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: BÁO CÁO TÀI CHÍNH & PHÂN TÍCH CHUYÊN SÂU (FINANCIAL REPORTS & ANALYTICS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Trực quan hóa dữ liệu, Đa chiều, Xuất báo cáo PDF/Excel)*
*Căn cứ kỹ thuật: Modules `dashboards`, `transactions`, `budgets` (`finora_be`), `device-preview/screens/reports/overview.html`*

---

## 1. TỔNG QUAN THIẾT KẾ & VAI TRÒ NGHIỆP VỤ

Màn hình **Báo cáo Tài chính (Reports)** là nơi người dùng nhìn nhận lại toàn bộ "bức tranh tài chính tổng thể" sau một chu kỳ chi tiêu (Tuần, Tháng, Quý hoặc Năm). 
Giao diện giải quyết 3 câu hỏi lớn của người dùng:
1. **"Tiền của tôi đã đi đâu?"** $\rightarrow$ Biểu đồ tròn **Donut Chart** phân bổ chi tiêu theo từng danh mục.
2. **"Dòng tiền thu - chi có lành mạnh không?"** $\rightarrow$ Thống kê 4 chỉ số vàng: *Thu nhập*, *Chi tiêu*, *Thặng dư ròng*, *Tỷ lệ tiết kiệm*.
3. **"Xu hướng chi tiêu tăng hay giảm so với quá khứ?"** $\rightarrow$ So sánh đối sánh chu kỳ (Month-over-Month, Year-over-Year).

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Dashboard / Thanh Navigation Bar]
              │
              └──► [Màn hình Báo cáo Phân tích Tài chính (Reports Overview)]
                         │
                         ├──► [Thanh chọn kỳ: "Tuần" | "Tháng" | "Năm" | "Tùy chọn"]
                         │
                         ├──► [Lưới 4 Chỉ số Sức khỏe Dòng tiền (Stat 4-Box Grid)]
                         │
                         ├──► [Biểu đồ Tròn Donut Chart Cơ cấu Chi tiêu]
                         │
                         ├──► [Danh sách Tỷ trọng Danh mục Chi tiết (% và Số tiền)] ──► [Chạm danh mục để xem GD con]
                         │
                         └──► [Nút Chia sẻ / Xuất file]:
                                   ├──► [Xuất Báo cáo PDF định dạng chuẩn đẹp Solarn]
                                   └──► [Xuất Dữ liệu Excel / CSV]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình Báo cáo Tài chính Tổng quan (Financial Reports Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/reports/overview.html`*

```text
+-------------------------------------------------------------+
| [<] Báo cáo Tài chính                     [📥 Xuất PDF] [ ⠇ ] |
+-------------------------------------------------------------+
| [<]                       Tháng 10, 2026                 [>] |
|                                                             |
| CHỌN KỲ:     ( ) Tuần      (•) Tháng      ( ) Năm     ( ) Tùy|
|                                                             |
| +---------------------------+ +---------------------------+ |
| | TỔNG THU NHẬP             | | TỔNG CHI TIÊU             | |
| | ₫ 35,000,000 VND          | | ₫ 18,200,000 VND          | |
| | 🟢 Tăng 12.5% so với T9   | | 🔴 Giảm 5.2% so với T9    | |
| +---------------------------+ +---------------------------+ |
| | THẶNG DƯ RÒNG             | | TỶ LỆ TÍCH LŨY            | |
| | +₫ 16,800,000 VND         | | 48.0%                     | |
| | ⭐ Vượt chỉ tiêu tháng     | | Mục tiêu: 40.0%           | |
| +---------------------------+ +---------------------------+ |
|                                                             |
| CƠ CẤU CHI TIÊU THEO DANH MỤC:                              |
|                                                             |
|                 ╭───────────────╮                           |
|              ╭──╯   38% Ăn uống ╰──╮                        |
|             │                      │                        |
|             │   TỔNG CHI TIÊU      │                        |
|             │   ₫ 18,200,000       │  [Biểu đồ Donut Chart] |
|             │                      │                        |
|              ╰──╮ 22% Nhà cửa   ╭──╯                        |
|                 ╰───────────────╯                           |
|                                                             |
| CHI TIẾT TỪNG DANH MỤC:                                     |
|                                                             |
| +---------------------------------------------------------+ |
| | [🍜] Ăn uống & Ẩm thực (38%)              ₫ 6,916,000   | |
| |      [========================----------------]         | |
| |      Nhà hàng: ₫ 4.2M  |  Cà phê: ₫ 1.5M  |  Đi chợ: ₫ 1.2M|
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [🏠] Nhà cửa & Tiện ích (22%)             ₫ 4,004,000   | |
| |      [==============--------------------------]         | |
| |      Tiền nhà: ₫ 3.5M  |  Điện nước & Net: ₫ 504k       | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [🚗] Di chuyển & Đi lại (15%)             ₫ 2,730,000   | |
| |      [==========------------------------------]         | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [🛍️] Mua sắm & Giải trí (15%)             ₫ 2,730,000   | |
| +---------------------------------------------------------+ |
| | [💊] Y tế & Khác (10%)                    ₫ 1,820,000   | |
+-------------------------------------------------------------+
```

---

## 4. QUY CHUẨN THỊ GIÁC & TƯƠNG TÁC BIỂU ĐỒ

* **Biểu đồ Donut Chart:**
  - Đường kính chuẩn di động: 220px, tâm rỗng hiển thị Tổng chi tiêu định dạng ngắn gọn (`₫ 18.2M`).
  - Màu sắc các lát cắt lấy trực tiếp từ mã màu của từng Danh mục gốc (`#FF5733` Ăn uống, `#3B82F6` Di chuyển...).
* **Tương tác chạm một điểm (Single-Touch Inspect):**
  - Khi người dùng chạm vào một lát cắt trên biểu đồ, lát cắt đó nở ra nhẹ 4px, hiển thị Tooltip chi tiết và tự động cuộn danh sách bên dưới đến đúng danh mục đó.
