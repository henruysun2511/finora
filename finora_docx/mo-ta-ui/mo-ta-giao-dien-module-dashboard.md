# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: TRANG CHỦ & BÁO CÁO TÀI CHÍNH TỔNG QUAN (DASHBOARD & FEEDS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Cảm xúc với AI Mascot, Tiết lộ tăng dần)*
*Căn cứ kỹ thuật: Module `dashboards`, `feeds`, `mascots` (`finora_be`), `device-preview/screens/home/dashboard.html`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & NGUYÊN TẮC TIẾT LỘ TĂNG DẦN

Dashboard là "bộ mặt trung tâm" của Finora, mở ra ngay khi người dùng khởi động ứng dụng. Thiết kế Dashboard áp dụng triệt để nguyên tắc **Kim tự tháp thông tin (Progressive Disclosure)**:

```
┌─────────────────────────────────────────────────────────────┐
│ CẤP ĐỘ 1: TỔNG QUAN TỨC THÌ (1 Giây)                        │
│ • Net Worth (Tài sản ròng) & Trạng thái cảm xúc AI Mascot    │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ CẤP ĐỘ 2: PHÂN TÍCH BỐI CẢNH (3-5 Giây)                     │
│ • Dòng tiền tháng: Thu - Chi - Tỷ lệ tiết kiệm (Savings %)  │
│ • Thẻ sức khỏe ngân sách & Cảnh báo khẩn cấp                │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│ CẤP ĐỘ 3: KHÁM PHÁ CHI TIẾT & HÀNH ĐỘNG                    │
│ • Biểu đồ dòng tiền (Cash Flow Area Chart)                  │
│ • Danh sách giao dịch mới nhất & Phím tắt ghi chép nhanh    │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Dashboard Chính (Home)]
       │
       ├──► [Avatar / Mascot Widget] ──► [Xem Chi tiết Tầng Tài chính & Đổi Mascot]
       │
       ├──► [Card Tổng Tài sản Ròng (Net Worth)] ──► [Chuyển sang Màn hình Wallets Overview]
       │
       ├──► [Widget Dòng tiền Tháng (Cashflow)] ──► [Màn hình Báo cáo phân tích chuyên sâu (Reports)]
       │
       ├──► [Thẻ Cảnh báo Ngân sách (Alert Card)] ──► [Chi tiết Ngân sách vượt ngưỡng]
       │
       ├──► [Giao dịch gần đây (Recent Transactions)] ──► [Sổ giao dịch (Daily Grid)]
       │
       └──► [FAB Trung tâm (+) Nổi bật] ──► [BottomSheet Thêm Giao dịch / Quét hóa đơn OCR]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình Dashboard Trang chủ (Home Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/home/dashboard.html`*

```text
+-------------------------------------------------------------+
| [Avatar] Chào Hoàng Long 👋               [ 👁 Ẩn ] [🔔 (2)] |
|          Tầng: Nhà Tích Lũy Vàng ⭐                         |
+-------------------------------------------------------------+
|                                                             |
| +---------------------------------------------------------+ |
| |  TỔNG TÀI SẢN RÒNG (NET WORTH)                          | |
| |  ₫ 158,500,000 VND                                      | |
| |                                                         | |
| |  [🤖 Mascot: Penny Đang Vui Vẻ 🎉]                      | |
| |  "Tháng này bạn đã tiết kiệm được 48% thu nhập, tuyệt vời!"|
| +---------------------------------------------------------+ |
|                                                             |
| DÒNG TIỀN THÁNG 10/2026                      [Chi tiết >]   |
| +---------------------------+ +---------------------------+ |
| | 🟢 TỔNG THU NHẬP          | | 🔴 TỔNG CHI TIÊU          | |
| | ₫ 35,000,000              | | ₫ 18,200,000              | |
| | ↑ 12.5% so với tháng trước| | ↓ 5.2% chi tiêu tiết kiệm | |
| +---------------------------+ +---------------------------+ |
|                                                             |
| THẶNG DƯ & TỶ LỆ TÍCH LŨY:                                  |
| Thặng dư ròng: +₫ 16,800,000 VND | Tỷ lệ tiết kiệm: 48.0%   |
| [========================------------------] (Mục tiêu 50%) |
|                                                             |
| CẢNH BÁO TÀI CHÍNH KHẨN CẤP:                                |
| +---------------------------------------------------------+ |
| | ⚠️ [Ăn uống ngoài] đã chạm 88% hạn mức ngân sách tháng!  | |
| |     Còn lại: ₫ 600,000 VND cho 10 ngày cuối tháng.      | |
| +---------------------------------------------------------+ |
|                                                             |
| GIAO DỊCH GẦN ĐÂY                           [Xem tất cả >]  |
| [🛒] Siêu thị WinMart+ (Ăn uống)        - ₫   342,000 VND   |
|      Hôm nay, 11:20 • Vietcombank Digibank                  |
|                                                             |
| [💵] Thưởng nóng dự án (Thu nhập)       + ₫ 2,000,000 VND   |
|      Hôm qua, 16:45 • MoMo Family                           |
+-------------------------------------------------------------+
| (*) [Trang chủ]   [Ngân sách]   (+)   [Tài khoản]   [Cá nhân] |
+-------------------------------------------------------------+
```

---

## 4. QUY CHUẨN THỊ GIÁC & TƯƠNG TÁC CẢM XÚC (AI MASCOT TIERS)

Theo chuẩn nghiệp vụ trong `finora_be` và triết lý thiết kế Finora:
* **Asset Tier (Tầng tài sản):**
  - `BRONZE`: Người mới bắt đầu (Mascot hướng dẫn tỉ mỉ, tập trung ghi chép nhỏ lẻ).
  - `SILVER`: Người tích lũy ổn định (Khuyến khích duy trì thói quen tiết kiệm).
  - `GOLD`: Nhà tích lũy vàng (Đạt tỷ lệ tiết kiệm > 40%, bắt đầu tìm hiểu đầu tư).
  - `PLATINUM / DIAMOND`: Tự do tài chính & Quản trị danh mục tài sản lớn.
* **Mascot Mood (Biểu cảm linh vật):**
  - `HAPPY` (Vui vẻ): Khi tỷ lệ tiết kiệm đạt chuẩn hoặc ngân sách dưới ngưỡng an toàn.
  - `NEUTRAL` (Bình thường): Dòng tiền ổn định.
  - `WORRIED` (Lo lắng): Khi có khoản chi đột biến hoặc ngân sách vượt > 90%.

---

## 5. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be/dashboard`)

| Thành phần Giao diện | Method | Endpoint Backend | Query Params | DTO Mapping |
| :--- | :---: | :--- | :--- | :--- |
| Toàn bộ dữ liệu Executive Dashboard | `GET` | `/dashboard/overview` | `DashboardQueryDto` (`month: "2026-10"`, `walletId?: string`) | `OverviewDashboardResponseDto` |
| Bóc tách Net Worth | `GET` | `/dashboard/overview` | - | `response.netWorth`, `response.currency` |
| Thẻ Tầng tài sản & Mascot | `GET` | `/dashboard/overview` | - | `response.assetTier` (`tier`, `title`, `mascotMood`, `nextTierThreshold`) |
| Thẻ Dòng tiền Tháng | `GET` | `/dashboard/overview` | - | `response.monthlyCashflow` (`income`, `expense`, `netCashflow`, `savingsRate`, `momIncomeChange`, `momExpenseChange`) |
| Danh sách cảnh báo khẩn cấp | `GET` | `/dashboard/overview` | - | `response.activeAlerts[]` |
| Danh sách giao dịch mới nhất | `GET` | `/dashboard/overview` | - | `response.recentTransactions[]` |
