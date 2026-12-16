# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: LỊCH TÀI CHÍNH & TRỰC QUAN ẢNH (FINANCIAL CALENDAR & VISUAL PHOTO TIMELINE)
*Dự án: FINORA — Trợ lý quản lý tài chính cá nhân & nhóm thông minh*  
*Phong cách thiết kế: Solarn FinTech Style (Sinh động, Trực quan hóa chi tiêu theo ngày, Hiệu ứng Fan-stack Album & Heatmap)*  
*Căn cứ kỹ thuật: Module `transactions`, `dashboards` (`finora_be`), `static-ui/ui-sample-3/screens/calendar.html`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & NGUYÊN TẮC TRỰC QUAN HÓA

Thay vì những bảng sao kê dạng danh sách văn bản khô khan, **Lịch Tài chính (Financial Calendar)** biến dòng tiền hàng ngày của người dùng thành một cuốn **"Nhật ký cuộc sống trực quan"**.

### 3 Nguyên tắc trải nghiệm cốt lõi:
1. **Dấu ấn thị giác bằng hình ảnh thực (Visual Memory Anchors)**:
   - Các giao dịch có ảnh hóa đơn, ảnh bữa ăn, ly cafe hoặc món đồ mua sắm được hiển thị thumbnail thu nhỏ trực tiếp ngay trong từng ô ngày trên lịch. Người dùng nhớ lại chính xác kỷ niệm chi tiêu mà không cần đọc từng con số.
2. **Bản đồ nhiệt độ chi tiêu (Spending Heatmap Glance)**:
   - Màu sắc và mức độ đậm nhạt của ô ngày phản ánh quy mô chi tiêu: Ngày không tiêu tiền (xanh lá nhạt/trắng), ngày chi tiêu bình thường (xanh Solarn), ngày bội chi đột biến (cam vàng / đỏ rực).
3. **Hiệu ứng chồng ảnh nghệ thuật (Fan-stack Multi-photo Effect)**:
   - Những ngày phát sinh nhiều giao dịch có ảnh sẽ được hiển thị dạng "xòe quạt" (Fan-stack rotation -12° và +10°) tạo cảm giác như một album ảnh polaroid sống động.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```text
[Tab "Giao dịch" / Bottom Nav] ──► [Icon Chuyển Chế Độ Lịch 📅]
                                             │
                                             ▼
                        ┌──────────────────────────────────────────────┐
                        │ MÀN HÌNH 1: LỊCH TÀI CHÍNH THÁNG (CALENDAR)  │
                        │ (Lưới 7 cột, Thumbnail ảnh, Tổng thu chi)   │
                        └──────────────────────┬───────────────────────┘
                                               │
                                 ┌─────────────┴─────────────┐
                                 │                           │
                                 ▼                           ▼
                   [Click vào một ô ngày bất kỳ]     [Nút "+ Thêm GD"]
                                 │                           │
                                 ▼                           ▼
                   ┌───────────────────────────┐ ┌───────────────────────────┐
                   │ MÀN HÌNH 2: BOTTOM SHEET  │ │ BottomSheet Thêm giao dịch│
                   │ CHI TIẾT GIAO DỊCH TRONG  │ │ mặc định nạp ngày đang xem│
                   │ NGÀY (DAILY DETAIL LIST)  │ └───────────────────────────┘
                   ├───────────────────────────┤
                   │ • Tổng thu / Tổng chi ngày│
                   │ • Danh sách từng giao dịch│
                   │ • Xem phóng to ảnh hóa đơn│
                   └───────────────────────────┘
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### 3.1. MÀN HÌNH 1: LƯỚI LỊCH CHI TIÊU THÁNG (MONTHLY CALENDAR VIEW)
*Tham chiếu mockup: `static-ui/ui-sample-3/screens/calendar.html`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             LỊCH CHI TIÊU            [ 📋 Danh sách]│
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [ < ]                    Tháng 10 · 2026                  [ > ] │
│  Tổng chi: ₫ 14.250.000 (33 giao dịch)         [ + Thêm GD ]     │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│    T2      T3      T4      T5      T6      T7      CN            │
│  ┌──────┬──────┬──────┬──────┬──────┬──────┬──────┐            │
│  │  28  │  29  │  30  │  1   │  2   │  3   │  4   │            │
│  │ (cũ) │ (cũ) │ (cũ) │ [☕] │ [  ] │ [🚗] │ [🛍️] │            │
│  │      │      │      │  55k │      │ 120k │ 350k │            │
│  ├──────┼──────┼──────┼──────┼──────┼──────┼──────┤            │
│  │  5   │  6   │  7   │  8   │  9   │  10  │  11  │            │
│  │ [🍜] │ [  ] │ [  ] │ [🖼️] │ [  ] │[🖼️🖼️]│ [🍔] │            │
│  │  45k │  0đ  │  0đ  │(Ảnh) │      │(Fan) │ 210k │            │
│  ├──────┼──────┼──────┼──────┼──────┼──────┼──────┤            │
│  │  12  │  13  │  14  │  15  │  16  │  17  │  18  │            │
│  │ [  ] │ [🛒] │ [  ] │ [⚡]  │ [🍕] │ [🎉] │ [☕] │            │
│  │      │ 850k │      │ 1.2M │ 180k │ 650k │  65k │            │
│  ├──────┼──────┼──────┼──────┼──────┼──────┼──────┤            │
│  │  19  │  20  │  21  │  22  │  23  │  24  │  25  │            │
│  │ [  ] │ [  ] │ [🥩] │ [  ] │ [🎬] │ [🚗] │ [  ] │            │
│  │  0đ  │  0đ  │ 450k │      │ 110k │  85k │      │            │
│  ├──────┼──────┼──────┼──────┼──────┼──────┼──────┤            │
│  │  26  │  27  │  28  │  29  │  30  │  31  │  1   │            │
│  │ [  ] │ [☕] │ [🍜] │      │      │      │(sau) │            │
│  │      │  35k │(Hnay)│      │      │      │      │            │
│  └──────┴──────┴──────┴──────┴──────┴──────┴──────┘            │
│                                                                  │
│  CHI TIẾT NGÀY ĐANG CHỌN: 28/10/2026 (HÔM NAY)                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 🍜  Bún bò Huế ăn trưa (Ảnh đính kèm 📷)        - ₫ 45.000 │  │
│  │     12:30 · Tiền mặt · Danh mục: Ăn uống                   │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ ☕  Cà phê muối chú Long                         - ₫ 25.000 │  │
│  │     08:15 · Ví MoMo · Danh mục: Cafe                       │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Các thành phần chính của Màn hình Lịch:
1. **Bộ chọn tháng (Month Navigator)**:
   - Nút mũi tên chuyển tháng trước / tháng sau.
   - Thống kê tóm tắt: Tổng chi trong tháng và số lượng giao dịch phát sinh.
2. **Lưới lịch 7 cột (Calendar Grid)**:
   - Các cột từ Thứ Hai (`T2`) đến Chủ Nhật (`CN`).
   - Các ô ngày chứa:
     - **Số ngày trong tháng** (1 đến 31).
     - **Trạng thái có ảnh (`has-photo`)**: Ô ngày đổi nền sang ảnh chụp món ăn/hóa đơn được crop vuông tinh tế, có lớp overlay mờ 15% để bảo đảm số ngày luôn đọc được rõ ràng.
     - **Trạng thái nhiều ảnh (`fan-stack`)**: Hiệu ứng 2-3 tấm ảnh xếp chồng nghiêng xòe quạt với badge góc hiển thị số lượng ảnh (vd: `[2]`).
     - **Ngày không tiêu tiền (`empty / 0đ`)**: Ô mờ nhẹ, biểu thị ngày kỷ luật tiết kiệm thành công (No-Spend Day).
     - **Ô ngày được chọn (`selected`)**: Viền xanh Solarn Blue đậm 2px, đổ bóng nhẹ.
3. **Khung chi tiết ngày bên dưới (Daily Detail Panel)**:
   - Khi chạm vào bất kỳ ô ngày nào, bảng danh sách bên dưới trượt lên mượt mà hiển thị toàn bộ các khoản thu/chi của riêng ngày đó.
   - Có thể nhấp vào từng mục để xem chi tiết giao dịch hoặc xem ảnh hóa đơn phóng to toàn màn hình.

---

## 4. MA TRẬN API BACKEND & CƠ CHẾ DỮ LIỆU LIÊN KẾT

Lưới lịch gọi API tối ưu hóa dữ liệu từ Backend (`finora_be`):

| Tác vụ | API Endpoint Backend | Tham số truyền | Dữ liệu trả về |
| :--- | :--- | :--- | :--- |
| **Lấy tổng quan lịch tháng** | `GET /api/v1/transactions` | `startDate=2026-10-01&endDate=2026-10-31&groupBy=day` | Mảng dữ liệu theo ngày: `{ date, totalExpense, totalIncome, transactionCount, coverPhotoUrl, photoCount }`. |
| **Lấy chi tiết 1 ngày** | `GET /api/v1/transactions` | `date=2026-10-28` | Danh sách đầy đủ các giao dịch phát sinh trong ngày cụ thể. |
| **Thêm nhanh giao dịch ngày đó** | `POST /api/v1/transactions` | `transactionDate: "2026-10-28"` | Tự động điền ngày đã chọn trên lịch vào form tạo mới. |

---

## 5. BẢNG MÃ MÀU & TOKENS THIẾT KẾ SOLAR FINTECH

- **Ô ngày bình thường**: Nền `#FFFFFF` (Light) / `#0E2232` (Dark), viền `#E2E8F0` / `#1B3549`.
- **Ô ngày No-Spend (Không tiêu tiền)**: Nền xanh lá cực nhạt `rgba(0, 183, 100, 0.08)`.
- **Ô ngày Bội chi (Chi > 1.500.000 ₫)**: Điểm nhấn viền hoặc badge cam đỏ `#EE343B`.
- **Hiệu ứng Fan-stack**: `transform: rotate(-12deg)` và `rotate(10deg)` với `border-radius: 8px` và đổ bóng mềm `box-shadow: 0 4px 10px rgba(0,0,0,0.15)`.
