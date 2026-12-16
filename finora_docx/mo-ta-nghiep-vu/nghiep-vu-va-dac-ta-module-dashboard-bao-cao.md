# TÀI LIỆU ĐẶC TẢ NGHIỆP VỤ & THIẾT KẾ MODULE DASHBOARD & BÁO CÁO PHÂN TÍCH

---

## 1. TỔNG QUAN HỆ THỐNG DASHBOARD

Module **Dashboard & Báo cáo Phân tích (Analytics & Reports)** đóng vai trò là "bộ não trực quan hóa" của FINORA. Module này không chỉ tổng hợp dữ liệu lịch sử từ các giao dịch mà còn sử dụng các mô hình phân tích dòng tiền và dự báo tương lai nhằm giúp người dùng ra quyết định tài chính thông minh.

### 1.1. Nguyên tắc cốt lõi khi tính toán chỉ số (Business Rules)
1. **Loại trừ tuyệt đối dòng tiền nội bộ (Non-expense/income flows)**:
   - Các giao dịch chuyển tiền giữa các tài khoản của cùng một người dùng (`transfers`): **Không** tính vào Thu hoặc Chi.
   - Các giao dịch giải ngân hoặc trả nợ vay (`loans`, `loan_payments`): **Không** tính vào Thu/Chi dòng tiền sinh hoạt thông thường.
   - Các khoản nạp vào quỹ tiết kiệm (`savings_contributions`): Bản chất là dịch chuyển tiền sang tài khoản tích lũy, **không** tính là chi phí.
2. **Lọc trạng thái dữ liệu hợp lệ**:
   - Chỉ tính các giao dịch đã xác nhận: `status = 'CONFIRMED'`.
   - Bỏ qua các giao dịch chưa duyệt từ ảnh/hóa đơn hoặc các giao dịch có cờ `exclude_from_report = true`.
3. **Phân quyền và Đa ví**:
   - Người dùng có thể lọc theo từng ví (`walletId`) hoặc xem dữ liệu hợp nhất toàn bộ ví họ sở hữu.
   - Khi xem hợp nhất, số tiền được tự động quy đổi về loại tiền tệ chính (`VND`) theo tỷ giá hệ thống.

---

## 2. DANH SÁCH CHI TIẾT 8 DASHBOARDS & MINH HỌA MÀN HÌNH

Hệ thống bao gồm **7 Dashboard dành cho người dùng cuối (User-Facing)** và **1 Dashboard dành cho ban quản trị nền tảng (Admin-Facing)**:

```
[FINORA DASHBOARDS]
├── 1. 🏠 Executive Financial Overview (Tổng quan Tài chính Tức thì - Trang chủ)
├── 2. 📈 Cash Flow & Trends (Dòng tiền & Xu hướng Chi tiêu)
├── 3. 🍕 Expense & Income Breakdown (Cơ cấu Thu - Chi theo Danh mục)
├── 4. 🎯 Budget Health & Burn-Rate (Sức khỏe Ngân sách & Tốc độ Tiêu tiền)
├── 5. 🤝 Debt, Loans & Liabilities (Sổ nợ, Trả góp & Đòn bẩy Tài chính)
├── 6. 📅 Financial Calendar & Upcoming Bills (Lịch Tài chính & Dự báo Tương lai)
├── 7. 👥 Shared Wallet & Social Expense (Ví chung, Nhóm & Gia đình)
└── 8. 🛡️ Admin & Platform Operations (Quản trị Vận hành Nền tảng)
```

---

### DASHBOARD 1: 🏠 Executive Financial Overview (Tổng quan Tài chính Tức thì)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Cung cấp bức tranh toàn cảnh "sức khỏe tài chính" của người dùng ngay trong **3 giây đầu tiên** mở ứng dụng. Hiển thị tài sản ròng, biến động dòng tiền tháng, danh hiệu linh vật (Mascot Rolly) và trung tâm cảnh báo khẩn cấp.

#### 2. Entity liên quan trong Codebase
- `Wallet` (`wallets`), `Account` (`accounts`)
- `Transaction` (`transactions`)
- `Budget` & `BudgetPeriod` (`budgets`, `budget_periods`)
- `RecurringTransaction` (`recurring_transactions`)
- `Loan` (`loans`)
- `User` (`users`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/overview`
* **Query Parameters**:
  - `walletId` (UUID, tùy chọn): Xem theo ví cụ thể; nếu để trống thì tính tổng tài sản ròng của tất cả ví thuộc quyền sở hữu.

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy tổng quan tài chính thành công",
  "data": {
    "netWorth": 158500000,
    "currency": "VND",
    "assetTier": {
      "tier": "GOLD",
      "title": "Nhà Tích Lũy Vàng",
      "mascotMood": "HAPPY",
      "nextTierThreshold": 200000000
    },
    "monthlyCashflow": {
      "month": "2026-10",
      "income": 35000000,
      "expense": 18200000,
      "netCashflow": 16800000,
      "savingsRate": 48.0,
      "momIncomeChange": 12.5,
      "momExpenseChange": -5.2
    },
    "accountsSummary": [
      {
        "id": "acc-01",
        "name": "Vietcombank Priority",
        "type": "BANK",
        "balance": 120500000,
        "isExcludedFromNetWorth": false
      },
      {
        "id": "acc-02",
        "name": "Thẻ Tín dụng Techcombank",
        "type": "CREDIT",
        "balance": -15000000,
        "isExcludedFromNetWorth": false
      },
      {
        "id": "acc-03",
        "name": "Ví MoMo",
        "type": "E_WALLET",
        "balance": 3000000,
        "isExcludedFromNetWorth": false
      }
    ],
    "activeAlerts": [
      {
        "type": "BUDGET_WARNING",
        "severity": "HIGH",
        "message": "Danh mục 'Ăn uống' đã tiêu 92% ngân sách tháng",
        "relatedEntityId": "budget-01"
      },
      {
        "type": "RECURRING_DUE_TODAY",
        "severity": "MEDIUM",
        "message": "Gói Netflix 4K (260.000 đ) sẽ được trừ tự động hôm nay",
        "relatedEntityId": "rec-01"
      }
    ],
    "recentTransactions": [
      {
        "id": "tx-01",
        "name": "Cà phê sáng Highlands",
        "amount": 55000,
        "type": "EXPENSE",
        "categoryName": "Cà phê",
        "transactionDate": "2026-10-19T08:30:00.000Z"
      }
    ]
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│ [Avatar] Chào Minh, buổi sáng!    [Ví Cá Nhân ▼] [🔔 2]│
├────────────────────────────────────────────────────────┤
│ ┌────────────────────────────────────────────────────┐ │
│ │ 💎 TÀI SẢN RÒNG (NET WORTH)            [👁️ Ẩn/Hiện]│ │
│ │  158.500.000 ₫                        [👑 GOLD TIER]│ │
│ │                                                      │ │
│ │  ┌───────────────┐ ┌───────────────┐ ┌─────────────┐ │ │
│ │  │ 🟢 Thu Tháng  │ │ 🔴 Chi Tháng  │ │ 🎯 Tiết kiệm│ │ │
│ │  │ +35.000.000 ₫ │ │ -18.200.000 ₫ │ │   48.0 %    │ │ │
│ │  │ (+12.5% MoM)  │ │ (-5.2% MoM)   │ │ [Thặng dư]  │ │ │
│ │  └───────────────┘ └───────────────┘ └─────────────┘ │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 💳 TÀI KHOẢN CỦA TÔI                     [Xem tất cả >] │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐     │
│ │ 🏛️ VCB Vàng  │ │ 💳 Techcom CC│ │ 🟣 Ví MoMo   │ ... │
│ │120.500.000 ₫ │ │-15.000.000 ₫ │ │ 3.000.000 ₫ │     │
│ └──────────────┘ └──────────────┘ └──────────────┘     │
│                                                        │
│ ⚠️ CẢNH BÁO NÓNG (ACTIVE ALERTS)                       │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 🟠 [Ngân sách] 'Ăn uống' đã tiêu 92% (Còn 300.000₫)│ │
│ │ 🔵 [Định kỳ] Netflix 4K (260.000₫) trừ tiền hôm nay│ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 🕒 GIAO DỊCH GẦN ĐÂY                     [Xem tất cả >] │
│  🍜 Cà phê sáng Highlands       -55.000 ₫   08:30 Hôm nay
│  💵 Lương chuyển khoản     +30.000.000 ₫   15/10/2026
└────────────────────────────────────────────────────────┘
```

- **Đầu trang (Header Banner)**: Thẻ nhận diện sang trọng màu gradient xanh navy tối (`#0B132B`). Số tiền **Tài sản ròng (Net Worth)** hiển thị cỡ chữ lớn (40px, font Outfit/Inter), bên cạnh có biểu tượng mắt để bật/tắt ẩn số dư. Cạnh đó là avatar linh vật Rolly đang mỉm cười đội vương miện nhỏ (Tier Gold).
- **Thẻ Dòng tiền Tháng (Monthly Stat Cards)**: 3 thẻ bo góc kính mờ (Glassmorphism):
  - *Thu nhập*: Chữ xanh lục (`#10B981`), mũi tên xanh $+12.5\%$.
  - *Chi tiêu*: Chữ đỏ cam (`#EF4444`), mũi tên $-5.2\%$.
  - *Tỷ lệ tiết kiệm*: Badge nổi bật `48.0% Savings Rate`.
- **Thanh trượt tài khoản (Horizontal Carousel)**: Các thẻ ATM, thẻ tín dụng mini bo tròn, quẹt ngang để xem số dư từng tài khoản.
- **Hộp cảnh báo khẩn cấp (Alert Widget)**: Đặt ngay trên danh sách gần đây với viền màu vàng/đỏ nhấp nháy nhẹ nếu có ngân sách bị chạm mốc cảnh báo.

---

### DASHBOARD 2: 📈 Cash Flow & Spending Trends (Dòng tiền & Xu hướng Chi tiêu)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Phân tích sâu dòng tiền vào/ra theo trục thời gian giúp người dùng nhận ra chu kỳ chi tiêu của bản thân: tiêu nhiều nhất vào thứ mấy trong tuần, khung giờ nào trong ngày, và so sánh với các tháng trước.

#### 2. Entity liên quan trong Codebase
- `Transaction` (`transactions`)
- `Category` (`categories`)
- `Wallet` (`wallets`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/cash-flow`
* **Query Parameters**:
  - `period`: `WEEK` | `MONTH` | `QUARTER` | `YEAR` (Mặc định: `MONTH`)
  - `walletId` (UUID, tùy chọn)
  - `startDate`, `endDate` (ISO Date, tùy chọn nếu muốn custom khoảng ngày)

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy dữ liệu xu hướng dòng tiền thành công",
  "data": {
    "period": "MONTH",
    "totalIncome": 35000000,
    "totalExpense": 18200000,
    "netSavings": 16800000,
    "timeline": [
      { "dateLabel": "Tuần 1", "income": 25000000, "expense": 4500000, "net": 20500000 },
      { "dateLabel": "Tuần 2", "income": 2000000, "expense": 5200000, "net": -3200000 },
      { "dateLabel": "Tuần 3", "income": 5000000, "expense": 4800000, "net": 200000 },
      { "dateLabel": "Tuần 4", "income": 3000000, "expense": 3700000, "net": -700000 }
    ],
    "dayOfWeekHeatmap": [
      { "dayOfWeek": "Thứ 2", "averageExpense": 280000 },
      { "dayOfWeek": "Thứ 3", "averageExpense": 310000 },
      { "dayOfWeek": "Thứ 4", "averageExpense": 290000 },
      { "dayOfWeek": "Thứ 5", "averageExpense": 350000 },
      { "dayOfWeek": "Thứ 6", "averageExpense": 850000, "isPeak": true },
      { "dayOfWeek": "Thứ 7", "averageExpense": 1200000, "isPeak": true },
      { "dayOfWeek": "Chủ Nhật", "averageExpense": 950000, "isPeak": true }
    ],
    "timeOfDayDistribution": {
      "morning": { "label": "Sáng (06h - 11h)", "amount": 2500000, "percentage": 13.7 },
      "lunch": { "label": "Trưa (11h - 14h)", "amount": 5800000, "percentage": 31.9 },
      "afternoon": { "label": "Chiều (14h - 18h)", "amount": 2100000, "percentage": 11.5 },
      "evening": { "label": "Tối & Đêm (18h - 06h)", "amount": 7800000, "percentage": 42.9 }
    }
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  XU HƯỚNG DÒNG TIỀN                   [Lọc ví ▼]    │
├────────────────────────────────────────────────────────┤
│  [ Tuần ]   ( Tháng )   [ Quý ]   [ Năm ]   [ Tùy chọn]│
├────────────────────────────────────────────────────────┤
│ ┌────────────────────────────────────────────────────┐ │
│ │  DÒNG TIỀN THÁNG 10/2026                           │ │
│ │  Thu: 35.000.000 ₫  │ Chi: 18.200.000 ₫ │ +16.800.000│
│ │                                                    │ │
│ │  30M ┤  █                                          │ │
│ │  20M ┤  █    █        █         █                  │ │
│ │  10M ┤  █ ░  █ ░      █ ░       █ ░                │ │
│ │   0M ┴──┴──┬─┴──┬─────┴──┬──────┴──┬────────────── │ │
│ │        Tuần 1   Tuần 2   Tuần 3   Tuần 4           │ │
│ │        [█ Thu nhập (Xanh)]   [░ Chi tiêu (Đỏ)]     │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 📊 NHỊP ĐỘ CHI TIÊU TRONG TUẦN (DAY-OF-WEEK)           │
│   T2  ── 280k                                          │
│   T3  ── 310k                                          │
│   T4  ── 290k                                          │
│   T5  ── 350k                                          │
│   T6  ────── 850k [🔥 Cuối tuần tăng]                 │
│   T7  ────────── 1.200k [🔥 Đỉnh điểm]                │
│   CN  ─────── 950k                                     │
│                                                        │
│ ⏰ KHUNG GIỜ CHI TIÊU NHIỀU NHẤT                      │
│   Sáng (06h-11h) : 13.7%  ░░░                          │
│   Trưa (11h-14h) : 31.9%  ░░░░░░░                      │
│   Tối  (18h-06h) : 42.9%  ░░░░░░░░░░ [Ăn ngoài & Sale]│
└────────────────────────────────────────────────────────┘
```

- **Bộ lọc thời gian Tab Bar (Pill Selector)**: Nút chuyển nhanh `Tuần | Tháng | Quý | Năm` gắn trên cùng.
- **Biểu đồ Cột Kép (Dual Bar Chart)**: Trục hoành là mốc thời gian (Tuần 1 $\rightarrow$ Tuần 4). Cột màu xanh lục (Thu) đặt song song cạnh cột đỏ cam (Chi). Chạm vào cột sẽ hiện tooltip kính mờ hiển thị số tiền thặng dư của tuần đó.
- **Biểu đồ nhiệt 7 ngày trong tuần (Day-of-Week Bar Chart)**: Cột các ngày Thứ 6, Thứ 7 và Chủ nhật đổi sang màu cam đỏ đậm rực rỡ với nhãn "Đỉnh điểm chi tiêu cuối tuần" để nhắc nhở người dùng chú ý giữ tiền cuối tuần.
- **Biểu đồ tròn Khung giờ vàng**: Biểu đồ Donut phân tích 4 buổi, làm nổi bật buổi Tối & Đêm chiếm gần 43% chi tiêu (ăn tối, xem phim, săn sale sàn thương mại điện tử).

---

### DASHBOARD 3: 🍕 Expense & Income Breakdown (Cơ cấu Thu - Chi theo Danh mục)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Giải phẫu chi tiết cấu trúc chi tiêu để tìm ra "lỗ hổng" tài chính, áp dụng quy tắc kinh điển **50/30/20** để đánh giá người dùng có đang tiêu xài quá tay cho nhu cầu linh hoạt (Wants) hay không.

#### 2. Entity liên quan trong Codebase
- `Transaction` (`transactions`)
- `Category` (`categories`)
- `Wallet` (`wallets`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/category-breakdown`
* **Query Parameters**:
  - `type`: `EXPENSE` | `INCOME` (Mặc định: `EXPENSE`)
  - `month`: `YYYY-MM` (Ví dụ: `2026-10`)
  - `walletId` (UUID, tùy chọn)

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy cơ cấu danh mục thành công",
  "data": {
    "totalExpense": 18200000,
    "currency": "VND",
    "rule503020Evaluation": {
      "needs": { "amount": 9500000, "percentage": 52.2, "targetPercentage": 50.0, "status": "OPTIMAL" },
      "wants": { "amount": 6200000, "percentage": 34.1, "targetPercentage": 30.0, "status": "SLIGHT_OVER" },
      "savings": { "amount": 2500000, "percentage": 13.7, "targetPercentage": 20.0, "status": "NEEDS_IMPROVEMENT" }
    },
    "categories": [
      {
        "id": "cat-food",
        "name": "Ăn uống",
        "icon": "🍜",
        "color": "#FF6B6B",
        "amount": 7200000,
        "percentage": 39.56,
        "subCategories": [
          { "id": "cat-food-dineout", "name": "Nhà hàng & Tiệc", "amount": 3500000, "percentage": 19.23 },
          { "id": "cat-food-grocery", "name": "Đi chợ / Siêu thị", "amount": 2500000, "percentage": 13.74 },
          { "id": "cat-food-coffee", "name": "Trà sữa / Cà phê", "amount": 1200000, "percentage": 6.59 }
        ]
      },
      {
        "id": "cat-housing",
        "name": "Nhà ở & Điện nước",
        "icon": "🏠",
        "color": "#4D96FF",
        "amount": 5500000,
        "percentage": 30.22,
        "subCategories": []
      },
      {
        "id": "cat-shopping",
        "name": "Mua sắm cá nhân",
        "icon": "🛍️",
        "color": "#FFD93D",
        "amount": 3200000,
        "percentage": 17.58,
        "subCategories": []
      }
    ],
    "topSpendingItems": [
      { "name": "Tiền thuê căn hộ tháng 10", "amount": 4800000, "categoryName": "Nhà ở", "date": "2026-10-05" },
      { "name": "Tiệc sinh nhật bạn tại Haidilao", "amount": 1850000, "categoryName": "Nhà hàng & Tiệc", "date": "2026-10-12" }
    ]
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  CƠ CẤU CHI TIÊU                      [Tháng 10 ▼]  │
├────────────────────────────────────────────────────────┤
│  ( Chi tiêu )                   [ Thu nhập ]           │
├────────────────────────────────────────────────────────┤
│                 ╭─────────────╮                        │
│             ╭──╯    CHI TIÊU   ╰──╮                    │
│            │   18.200.000 ₫       │                    │
│            │                      │   🍩 BIỂU ĐỒ DONUT │
│             ╰──╮  Ăn uống 39.6% ╭─╯   ĐA TẦNG          │
│                 ╰─────────────╯                        │
│                                                        │
│ ⚖️ ĐÁNH GIÁ THEO QUY TẮC 50 / 30 / 20                 │
│ ┌────────────────────────────────────────────────────┐ │
│ │ [███████████████████░░░░░░░░░░░░░░░░░▒▒▒▒▒▒]       │ │
│ │ 🔵 Nhu cầu (Needs)  : 52.2% (Mục tiêu 50%) [Chuẩn] │ │
│ │ 🟣 Mong muốn (Wants): 34.1% (Mục tiêu 30%) [Vượt nhẹ]│
│ │ 🟢 Tích lũy (Savings): 13.7% (Mục tiêu 20%) [Cần tăng]│
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 📋 PHÂN TÍCH CHI TIẾT DANH MỤC           [Xếp theo: %] │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 🍜 Ăn uống (39.56%)                  7.200.000 ₫ ▲ │ │
│ │   ├── 🍲 Nhà hàng / Tiệc (19.2%)     3.500.000 ₫   │ │
│ │   ├── 🛒 Đi chợ / Siêu thị (13.7%)   2.500.000 ₫   │ │
│ │   └── ☕ Cà phê / Trà sữa (6.6%)     1.200.000 ₫   │ │
│ ├────────────────────────────────────────────────────┤ │
│ │ 🏠 Nhà ở & Tiện ích (30.22%)         5.500.000 ₫ ▼ │ │
│ ├────────────────────────────────────────────────────┤ │
│ │ 🛍️ Mua sắm cá nhân (17.58%)          3.200.000 ₫ ▼ │ │
│ └────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

- **Biểu đồ Donut tương tác (Interactive Donut Chart)**:
  - Nằm ở trung tâm nửa trên màn hình. Mỗi lát cắt danh mục mang một màu sắc HSL riêng biệt.
  - Khi người dùng chạm ngón tay vào lát cắt *Ăn uống* $\rightarrow$ Biểu đồ phóng to nhẹ (micro-animation), tâm biểu đồ hiện số tiền `7.200.000 đ` và tỷ lệ `39.6%`.
- **Thanh đo quy chuẩn 50/30/20 (Tri-color Gauge)**:
  - Một thanh dài chia làm 3 khúc màu: Nhu cầu (52% - Xanh dương), Mong muốn (34% - Tím), Tích lũy (14% - Xanh ngọc). Kèm nhãn đánh giá thông minh từ AI: *"Bạn đang tiêu vượt 4% cho mong muốn giải trí tháng này"*.
- **Danh sách Danh mục dạng Accordion (Drill-down List)**:
  - Danh sách xếp hạng từ cao xuống thấp. Bấm vào danh mục "Ăn uống" sẽ trượt xổ ra các danh mục con (Đi chợ, Cà phê, Nhà hàng) với thanh mini-progress bar.

---

### DASHBOARD 4: 🎯 Budget Health & Burn-Rate (Sức khỏe Ngân sách & Tốc độ Tiêu tiền)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Giám sát việc tuân thủ ngân sách trong tháng, cảnh báo sớm nguy cơ "cháy túi" trước ngày nhận lương tiếp theo bằng chỉ số tốc độ tiêu tiền hàng ngày (Burn Rate) và dự báo ngày hết tiền.

#### 2. Entity liên quan trong Codebase
- `Budget` (`budgets`)
- `BudgetPeriod` (`budget_periods`)
- `Transaction` (`transactions`)
- `Category` (`categories`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/budget-health`
* **Query Parameters**:
  - `month`: `YYYY-MM` (Ví dụ: `2026-10`)
  - `walletId` (UUID, tùy chọn)

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy dữ liệu sức khỏe ngân sách thành công",
  "data": {
    "month": "2026-10",
    "daysPassed": 19,
    "daysRemaining": 12,
    "totalBudgetLimit": 20000000,
    "totalSpent": 15800000,
    "remainingBudget": 4200000,
    "spentPercentage": 79.0,
    "burnRateMetrics": {
      "actualDailyBurnRate": 831578,
      "recommendedDailyBurnRate": 350000,
      "projectedMonthEndExpense": 25778936,
      "projectedRunwayDate": "2026-10-24",
      "willOverspend": true,
      "estimatedOverspendAmount": 5778936
    },
    "categoryBudgets": [
      {
        "budgetId": "bg-01",
        "categoryName": "Ăn uống",
        "icon": "🍜",
        "limitAmount": 6000000,
        "spentAmount": 5700000,
        "remainingAmount": 300000,
        "spentPercentage": 95.0,
        "status": "WARNING",
        "colorStatus": "ORANGE"
      },
      {
        "budgetId": "bg-02",
        "categoryName": "Mua sắm",
        "icon": "🛍️",
        "limitAmount": 3000000,
        "spentAmount": 3400000,
        "remainingAmount": -400000,
        "spentPercentage": 113.3,
        "status": "EXCEEDED",
        "colorStatus": "RED"
      },
      {
        "budgetId": "bg-03",
        "categoryName": "Xăng xe & Di chuyển",
        "icon": "🚗",
        "limitAmount": 1500000,
        "spentAmount": 800000,
        "remainingAmount": 700000,
        "spentPercentage": 53.3,
        "status": "GOOD",
        "colorStatus": "GREEN"
      }
    ]
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  SỨC KHỎE NGÂN SÁCH                   [Tháng 10 ▼]  │
├────────────────────────────────────────────────────────┤
│                   ╭───────────╮                        │
│                ╭──╯   79.0%   ╰──╮   ĐỒNG HỒ TỐC ĐỘ    │
│               │     ĐÃ CHI TIÊU   │   BURN-RATE GAUGE  │
│               │ 15.8M / 20.0M ₫   │                    │
│                ╰─────────────────╯                     │
│               Ngày 19/31 (Đã qua 61% số ngày)          │
│                                                        │
│ ⚠️ DỰ BÁO CỦA AI VỀ TỐC ĐỘ TIÊU TIỀN                  │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 🚨 CẢNH BÁO BỘI CHI CUỐI THÁNG:                     │ │
│ │ • Bạn đang tiêu: 831.000 ₫/ngày (Quá nhanh!)       │ │
│ │ • Hạn mức an toàn còn lại: 350.000 ₫/ngày          │ │
│ │ • Dự kiến CẠN SẠCH NGÂN SÁCH vào ngày: 24/10        │ │
│ │   (Sớm hơn 7 ngày so với cuối tháng)                │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 🚦 TIẾN ĐỘ TỪNG DANH MỤC NGÂN SÁCH                     │
│                                                        │
│ 🛍️ Mua sắm: 3.4M / 3.0M ₫ (113.3%)                     │
│ [████████████████████████████████] 🔴 BỘI CHI -400.000₫│
│                                                        │
│ 🍜 Ăn uống: 5.7M / 6.0M ₫ (95.0%)                      │
│ [███████████████████████████░░░░░] 🟠 CÒN 300.000₫     │
│                                                        │
│ 🚗 Di chuyển: 800k / 1.5M ₫ (53.3%)                    │
│ [███████████████░░░░░░░░░░░░░░░░░] 🟢 CÒN 700.000₫     │
└────────────────────────────────────────────────────────┘
```

- **Đồng hồ đo tốc độ tiêu tiền (Speedometer / Semi-Donut Gauge)**:
  - Kim đo hiển thị mức độ chi tiêu: $79\%$ ngân sách đã đi qua khi tháng mới trôi qua $61\%$ thời gian.
- **Thẻ dự báo cảnh báo AI (Runway Warning Card)**:
  - Nền cam viền đỏ nổi bật: *"Với tốc độ tiêu 831.000 đ/ngày hiện tại, bạn dự kiến sẽ hết sạch tiền ngân sách vào ngày **24/10** (trước hạn 7 ngày). Hãy hạ tốc độ chi tiêu xuống mức an toàn **350.000 đ/ngày**"*.
- **Danh sách thanh tiến độ đèn giao thông (Traffic-Light Progress Bars)**:
  - Danh mục *Mua sắm* có vạch đỏ rực kèm chữ `-400.000 đ (Bội chi 113%)`.
  - Danh mục *Ăn uống* vạch màu vàng cam (95%), icon rung nhẹ cảnh báo.
  - Danh mục *Di chuyển* vạch xanh lá cây êm dịu (53.3%).

---

### DASHBOARD 5: 🤝 Debt, Loans & Liabilities (Sổ nợ, Trả góp & Đòn bẩy)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Bảo đảm người dùng không bao giờ quên các khoản tiền người khác nợ mình và các nghĩa vụ nợ phải trả (bạn bè, người thân, thẻ tín dụng, ngân hàng trả góp), đồng thời cảnh báo rủi ro đòn bẩy.

#### 2. Entity liên quan trong Codebase
- `Loan` (`loans`), `LoanPayment` (`loan_payments`)
- `User` (`users`), `Wallet` (`wallets`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/debts`
* **Query Parameters**:
  - `walletId` (UUID, tùy chọn)

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy dữ liệu sổ nợ & trả góp thành công",
  "data": {
    "totalReceivables": 14500000,
    "totalPayables": 22000000,
    "netDebtPosition": -7500000,
    "debtToAssetRatio": 13.88,
    "overdueStats": {
      "overdueReceivableCount": 1,
      "overdueReceivableAmount": 3000000,
      "overduePayableCount": 0,
      "overduePayableAmount": 0
    },
    "topDebtors": [
      {
        "counterpartyName": "Trần Văn Nam",
        "counterpartyUserId": "u-nam-uuid",
        "type": "LENT",
        "remainingAmount": 8000000,
        "dueDate": "2026-11-01",
        "isOverdue": false
      },
      {
        "counterpartyName": "Lê Thị Bích",
        "counterpartyUserId": null,
        "type": "LENT",
        "remainingAmount": 3000000,
        "dueDate": "2026-10-15",
        "isOverdue": true,
        "daysOverdue": 4
      }
    ],
    "installments": [
      {
        "loanId": "loan-macbook",
        "counterpartyName": "Trả góp Macbook Air M3",
        "totalPrincipal": 28000000,
        "paidAmount": 14000000,
        "remainingAmount": 14000000,
        "progressPercentage": 50.0,
        "nextDueDate": "2026-10-25",
        "nextDueAmount": 2333000
      }
    ]
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  SỔ NỢ & NGHĨA VỤ TÀI CHÍNH                         │
├────────────────────────────────────────────────────────┤
│ ┌─────────────────────────┐ ┌────────────────────────┐ │
│ │ 🟢 BẠN BÈ NỢ TÔI        │ │ 🔴 TÔI ĐANG NỢ         │ │
│ │ (CẦN THU VỀ)            │ │ (PHẢI TRẢ)             │ │
│ │  14.500.000 ₫           │ │  22.000.000 ₫          │ │
│ │  2 người nợ (1 trễ hẹn) │ │  1 khoản trả góp       │ │
│ └─────────────────────────┘ └────────────────────────┘ │
│              Vị thế nợ ròng: -7.500.000 ₫               │
│                                                        │
│ 🚨 KHOẢN NỢ TRỄ HẠN (CẦN ĐÒI NGAY)                     │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 👤 Lê Thị Bích              3.000.000 ₫ [🔴 Trễ 4 ngày]
│ │   Hạn trả: 15/10/2026       [💬 Nhắn tin nhắc nợ]  │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ ⏳ NỢ ĐẾN HẠN SẮP TỚI                                  │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 👤 Trần Văn Nam             8.000.000 ₫ (Còn 13 ngày)│
│ │   Hạn trả: 01/11/2026       [Chi tiết >]           │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 📱 TIẾN ĐỘ TRẢ GÓP (INSTALLMENTS)                      │
│ ┌────────────────────────────────────────────────────┐ │
│ │ Macbook Air M3 (Kỳ 6/12)            Đã trả: 50%    │ │
│ │ [████████████████░░░░░░░░░░░░░░░░] Còn 14.000.000 ₫ │ │
│ │ Kỳ tới: 25/10 (còn 6 ngày)          2.333.000 ₫    │ │
│ │ [Nút: Thanh toán ngay]                               │ │
│ └────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

- **Khối đối xứng Thu - Trả (Split Balance Card)**:
  - Nửa trái (Màu xanh lục ngọc): **Cần thu về** `14.500.000 đ` (Bạn bè nợ tôi).
  - Nửa phải (Màu đỏ san hô): **Cần trả nợ** `22.000.000 đ` (Tôi đang nợ).
  - Ở giữa là con số ròng `Vị thế: -7.500.000 đ`.
- **Thẻ Trả góp thông minh (Installment Tracker Widget)**:
  - Hiển thị card tiến độ dạng pin sạc `[████████░░░░░░░░] 50%`. Đã trả 6/12 tháng.
  - Ngày đến hạn kế tiếp `25/10 (còn 6 ngày)` kèm nút bấm tiện ích *"Thanh toán ngay"*.
- **Danh sách nhắc nợ (Actionable Debt List)**:
  - Bản ghi của *Lê Thị Bích* bị gắn nhãn đỏ `Quá hạn 4 ngày`. Cạnh đó có nút bấm biểu tượng bong bóng chat *"Nhắc nợ qua tin nhắn"*. Bấm vào sẽ mở thẳng khung chat DM trong app với tin nhắn gợi ý mẫu lịch sự.

---

### DASHBOARD 6: 📅 Financial Calendar & Upcoming Bills (Lịch Tài chính & Dự báo Tương lai)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Hiển thị lịch chi tiêu trực quan theo từng ngày (kèm ảnh khoảnh khắc/hóa đơn), đồng thời dự báo dòng tiền 30 ngày tới dựa trên các hóa đơn cố định lặp lại (`recurring_transactions`).

#### 2. Entity liên quan trong Codebase
- `Transaction` (`transactions`)
- `RecurringTransaction` (`recurring_transactions`)
- `Account` (`accounts`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/calendar`
* **Query Parameters**:
  - `month`: `YYYY-MM` (Mặc định: tháng hiện tại)
  - `walletId` (UUID, tùy chọn)

* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy dữ liệu lịch tài chính thành công",
  "data": {
    "month": "2026-10",
    "days": [
      {
        "date": "2026-10-18",
        "totalIncome": 0,
        "totalExpense": 1250000,
        "transactionCount": 4,
        "highlightPhotoUrl": "https://cdn.finora.app/moments/coffee-18.jpg",
        "hasSpikeExpense": true
      },
      {
        "date": "2026-10-19",
        "totalIncome": 0,
        "totalExpense": 150000,
        "transactionCount": 2,
        "highlightPhotoUrl": null,
        "hasSpikeExpense": false
      }
    ],
    "upcomingBillsSummary": {
      "totalUpcoming30Days": 6860000,
      "projectedDisposableCash": 113640000,
      "bills": [
        {
          "id": "rec-01",
          "name": "Tiền thuê trọ & dịch vụ",
          "amount": 4500000,
          "nextRunDate": "2026-11-01",
          "frequency": "MONTHLY",
          "daysRemaining": 13
        },
        {
          "id": "rec-02",
          "name": "Gói bảo hiểm sức khỏe FWD",
          "amount": 2100000,
          "nextRunDate": "2026-10-28",
          "frequency": "MONTHLY",
          "daysRemaining": 9
        },
        {
          "id": "rec-03",
          "name": "Netflix Premium",
          "amount": 260000,
          "nextRunDate": "2026-10-19",
          "frequency": "MONTHLY",
          "daysRemaining": 0
        }
      ]
    }
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  LỊCH TÀI CHÍNH & HÓA ĐƠN             [< 10/2026 >] │
├────────────────────────────────────────────────────────┤
│   T2     T3     T4     T5     T6     T7     CN         │
│  ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐      │
│  │ 12 │ │ 13 │ │ 14 │ │ 15 │ │ 16 │ │ 17 │ │ 18 │      │
│  │ 🔴 │ │ 🔴 │ │ 🟢 │ │    │ │ 🔴 │ │ 🔴 │ │[🖼️]│      │
│  └────┘ └────┘ └────┘ └────┘ └────┘ └────┘ └────┘      │
│  │ 19 │ │ 20 │ │ 21 │ │ 22 │ │ 23 │ │ 24 │ │ 25 │      │
│  │(Nay) │    │ │    │ │    │ │    │ │    │ │ ⚡ │      │
│  └────┘ └────┘ └────┘ └────┘ └────┘ └────┘ └────┘      │
│  * Chú thích: 🟢 Có thu | 🔴 Có chi | [🖼️] Ảnh khoảnh khắc
│                                                        │
│ 💵 DÒNG TIỀN KHẢ DỤNG THỰC TẾ (DISPOSABLE CASH)        │
│ ┌────────────────────────────────────────────────────┐ │
│ │ Số dư thực có              : 120.500.000 ₫         │ │
│ │ Trừ: Hóa đơn cố định 30 ngày:  -6.860.000 ₫         │ │
│ │ ─────────────────────────────────────────────────  │ │
│ │ 💰 TIỀN THỰC SỰ ĐƯỢC PHÉP TIÊU: 113.640.000 ₫     │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ ⏰ HÓA ĐƠN CỐ ĐỊNH SẮP TRỪ (ĐỊNH KỲ)                   │
│ ┌────────────────────────────────────────────────────┐ │
│ │ 🎬 Netflix Premium        -260.000 ₫   [Hôm nay!]  │ │
│ │ 🛡️ Bảo hiểm FWD        -2.100.000 ₫   [Còn 9 ngày]│ │
│ │ 🏠 Tiền thuê căn hộ    -4.500.000 ₫   [Còn 13 ngày]││
│ └────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────┘
```

- **Khung lưới Lịch tháng (Calendar Grid / Phong cách Locket)**:
  - 7 cột tương ứng từ Thứ 2 $\rightarrow$ Chủ Nhật.
  - Những ngày có ảnh giao dịch (`photoUrl`): Ô lịch hiển thị ảnh nền thumbnail nhỏ xinh bo góc. Chạm vào ô ngày sẽ hiện pop-up lướt xem ảnh và danh sách chi tiêu của ngày đó.
  - Ngày có chi tiêu tăng đột biến (`hasSpikeExpense`): Đánh dấu chấm đỏ nhấp nháy.
- **Dòng tiền Khả dụng Thực tế (Projected Disposable Cash)**:
  - Thẻ làm nổi bật con số `113.640.000 đ`: *"Đây là số tiền bạn thực sự có thể chi tiêu thoải mái sau khi đã trừ đi 6.860.000 đ các hóa đơn cố định sắp tới"*.
- **Danh sách đếm ngược hóa đơn (Upcoming Timeline)**:
  - Danh sách xếp theo ngày gần nhất: Thẻ Netflix (Hôm nay), Bảo hiểm (còn 9 ngày), Tiền nhà (còn 13 ngày).

---

### DASHBOARD 7: 👥 Shared Wallet & Group Expense (Ví chung, Nhóm & Gia đình)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Phục vụ nhu cầu quản lý tài chính cho các ví dùng chung nhiều người (Vợ chồng, Cặp đôi, Bạn thuê chung nhà, Nhóm bạn đi phượt). Trả lời câu hỏi: *Ai chi nhiều nhất? Ai nợ ai bao nhiêu tiền để cấn trừ tiền nhanh nhất?*

#### 2. Entity liên quan trong Codebase
- `Wallet` (`wallets`), `WalletMember` (`wallet_members`)
- `Transaction` (`transactions`)
- `ExpenseSplit` (`expense_splits`), `SplitParticipant` (`split_participants`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/dashboard/shared-wallet/:walletId`
* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy thống kê ví chung thành công",
  "data": {
    "walletId": "wallet-family-01",
    "walletName": "Gia Đình Nhỏ 🏡",
    "totalSpent": 24500000,
    "currency": "VND",
    "memberContributions": [
      {
        "userId": "u-husband",
        "fullName": "Trần Minh",
        "avatar": "https://cdn.finora.app/avatars/minh.jpg",
        "totalPaid": 16000000,
        "percentage": 65.31
      },
      {
        "userId": "u-wife",
        "fullName": "Nguyễn Mai",
        "avatar": "https://cdn.finora.app/avatars/mai.jpg",
        "totalPaid": 8500000,
        "percentage": 34.69
      }
    ],
    "settlementMatrix": {
      "isBalanced": false,
      "suggestedSettlements": [
        {
          "fromUserId": "u-wife",
          "fromUserName": "Nguyễn Mai",
          "toUserId": "u-husband",
          "toUserName": "Trần Minh",
          "amount": 3750000,
          "reason": "Cân bằng chi phí sinh hoạt tháng 10 (chia đều 50-50)"
        }
      ]
    }
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────┐
│  ←  VÍ GIA ĐÌNH NHỎ 🏡                   [Tháng 10 ▼]  │
├────────────────────────────────────────────────────────┤
│  TỔNG CHI TIÊU CẢ NHÓM: 24.500.000 ₫                   │
│                                                        │
│  TỶ LỆ ĐÓNG GÓP THỰC TẾ (WHO PAID WHAT?)               │
│  [Trần Minh: 65.3% █████████████] [Nguyễn Mai: 34.7% ░░░]│
│                                                        │
│  • 👨 Trần Minh : Đã chi 16.000.000 ₫ (65.31%)        │
│  • 👩 Nguyễn Mai: Đã chi  8.500.000 ₫ (34.69%)        │
│                                                        │
│ 🔄 MA TRẬN BÙ TRỪ CÔNG NỢ TỐI ƯU                       │
│ ┌────────────────────────────────────────────────────┐ │
│ │ Mục tiêu ví: Chia đều 50% - 50% (Mỗi người 12.25M)  │ │
│ │                                                    │ │
│ │ GỢI Ý THANH TOÁN GỌN NHẸ:                           │ │
│ │  👩 Nguyễn Mai  ──────── 3.750.000 ₫ ───────► 👨 Trần Minh│
│ │                                                    │ │
│ │ [ 📲 Tạo mã VietQR thanh toán tự động ]             │ │
│ └────────────────────────────────────────────────────┘ │
│                                                        │
│ 📑 CÁC HÓA ĐƠN CHUNG GẦN ĐÂY                           │
│  🛒 Đi siêu thị Co.opmart      1.800.000 ₫ (Mai trả)   │
│  💡 Tiền điện nước tháng 10    2.400.000 ₫ (Minh trả)  │
└────────────────────────────────────────────────────────┘
```

- **Vòng tròn đóng góp thành viên (Member Contribution Donut)**:
  - Vòng tròn chia lát cắt theo Avatar của các thành viên. Hiển thị rõ tỷ lệ phần trăm số tiền mà mỗi người đã thực tế thanh toán cho nhóm.
- **Thẻ Bù trừ Công nợ Tối ưu (Smart Debt Settlement Card)**:
  - Thay vì để các thành viên chuyển khoản qua lại lộn xộn, hệ thống hiển thị một thẻ hướng dẫn súc tích:
    > **Gợi ý quyết toán:** `Nguyễn Mai` $\rightarrow$ chuyển `3.750.000 đ` cho `Trần Minh`.
  - Có nút bấm **"Chuyển khoản ngay"** tích hợp tạo mã VietQR chuẩn NAPAS247 kèm nội dung chuyển khoản tự động.

---

### DASHBOARD 8: 🛡️ Admin & Platform Operations (Quản trị Vận hành Nền tảng)

#### 1. Mục tiêu & Mô tả nghiệp vụ
Dành riêng cho Web Admin và đội ngũ vận hành hệ thống để theo dõi tăng trưởng người dùng, quy mô dòng tiền toàn sàn (GMV), độ chính xác của AI phân loại hóa đơn và sức khỏe hạ tầng thời gian thực.

#### 2. Entity liên quan trong Codebase
- `User` (`users`), `Transaction` (`transactions`)
- `DirectMessage` (`direct_messages`), `AuditLog` (`audit_logs`)

#### 3. Đặc tả API & Response mẫu
* **Endpoint**: `GET /api/v1/admin/dashboard/operations`
* **Quyền hạn yêu cầu**: `@Permissions(SYSTEM_PERMISSIONS.SYSTEM_ADMIN)`
* **Response Mẫu (HTTP 200 OK)**:
```json
{
  "statusCode": 200,
  "message": "Lấy dữ liệu vận hành nền tảng thành công",
  "data": {
    "userGrowth": {
      "totalUsers": 12540,
      "dau": 3420,
      "mau": 9850,
      "weeklyRetentionRate": 68.4
    },
    "platformMetrics": {
      "totalTransactionsCount": 184500,
      "dailyTransactionsCount": 2450,
      "grossMerchandiseVolume": 45800000000
    },
    "aiClassifierPerformance": {
      "totalInferences": 85000,
      "autoAcceptedRate": 88.5,
      "userOverriddenRate": 11.5,
      "averageLatencyMs": 340
    },
    "systemHealth": {
      "activeSocketConnections": 842,
      "apiLatencyP95Ms": 125,
      "errorRate5xxPercentage": 0.02,
      "status": "HEALTHY"
    }
  }
}
```

#### 4. Dashboard hiển thị ra màn hình như thế nào?

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ 🛡️ FINORA ADMIN CONSOLE                      [Admin: Henry Sun ▼] [Đăng xuất]│
├──────────────┬─────────────────────────────────────────────────────────────┤
│ 📊 Overview  │ TỔNG QUAN VẬN HÀNH TOÀN SÀN                                 │
│ 👥 Users     ├───────────────┬───────────────┬──────────────┬──────────────┤
│ 💳 Payments  │ DAU (Hôm nay) │ MAU           │ TỔNG GMV     │ ĐỘ CHÍNH XÁC │
│ 🤖 AI Ops    │ 3.420 users   │ 9.850 users   │ 45.8 Tỷ VNĐ  │ AI CLASSIFIER│
│ ⚙️ System    │ (+8.4% WoW)   │ (+14.2% MoM)  │ (+18.5%)     │ 88.5% (Tốt)  │
│              ├───────────────┴───────────────┴──────────────┴──────────────┤
│              │ 📈 BIỂU ĐỒ TẢI LƯỢNG GIAO DỊCH THEO GIỜ                     │
│              │ 300 ┤              ╭─╮                                      │
│              │ 200 ┤        ╭──╮ ╭╯ ╰╮                                     │
│              │ 100 ┤  ╭─╮  ╭╯  ╰─╯   ╰╮                                    │
│              │   0 ┴──┴──┴─┴──┴──┴──┴──┴─┴───────────────────────────────  │
│              │     00h   06h   12h   18h   23h                             │
│              ├──────────────────────────────┬──────────────────────────────┤
│              │ ⚡ SỨC KHỎE HẠ TẦNG          │ 🤖 HIỆU NĂNG AI PHÂN LOẠI    │
│              │ • Active Sockets: 842 conn   │ • Tổng lượt inference: 85.000│
│              │ • P95 Latency   : 125 ms     │ • Tự sửa Category   : 11.5%  │
│              │ • Error 5xx     : 0.02% (Ổn) │ • Độ trễ AI trung bình: 340ms│
└──────────────┴──────────────────────────────┴──────────────────────────────┘
```

- **Giao diện Web Admin phong cách Dark Mode chuyên nghiệp**:
  - Thanh Navbar bên trái với biểu tượng FINORA Admin.
  - Hàng thẻ chỉ số chính viền phát sáng (Glow border): *DAU/MAU, Tổng dòng tiền GMV, Tỷ lệ chính xác AI*.
- **Biểu đồ sóng Spline Area Chart**: Thể hiện lượng người dùng trực tuyến theo từng giờ trong ngày.
- **Thước đo hiệu suất AI (AI Gauge Chart)**: Đạt $88.5\%$ chính xác, gắn nhãn xanh lục *Tốt*.

---

## 3. BẢNG TỔNG HỢP ROUTE API MODULE DASHBOARD

| STT | Phương thức | Đường dẫn API | Mục đích nghiệp vụ |
| :---: | :---: | :--- | :--- |
| 1 | `GET` | `/api/v1/dashboard/overview` | Tổng quan tài sản ròng, dòng tiền tháng, danh hiệu Mascot & cảnh báo khẩn cấp |
| 2 | `GET` | `/api/v1/dashboard/cash-flow` | Dữ liệu xu hướng thu - chi, thặng dư ròng, biểu đồ nhiệt theo thứ & khung giờ |
| 3 | `GET` | `/api/v1/dashboard/category-breakdown` | Phân tích cơ cấu danh mục thu/chi đa tầng, đánh giá quy chuẩn 50/30/20 |
| 4 | `GET` | `/api/v1/dashboard/budget-health` | Tốc độ tiêu tiền (Burn rate), dự báo ngày cạn ngân sách, tiến độ đèn giao thông |
| 5 | `GET` | `/api/v1/dashboard/debts` | Quản lý sổ nợ, tỷ lệ đòn bẩy, danh sách con nợ trễ hạn & tiến độ trả góp |
| 6 | `GET` | `/api/v1/dashboard/calendar` | Lịch tài chính dạng lưới ảnh (Locket), dự báo chi phí cố định 30 ngày tới |
| 7 | `GET` | `/api/v1/dashboard/shared-wallet/:walletId` | Báo cáo chi tiêu ví chung nhóm/gia đình, tỷ lệ đóng góp & ma trận bù trừ nợ |
| 8 | `GET` | `/api/v1/admin/dashboard/operations` | Dashboard vận hành hệ thống, GMV toàn sàn, hiệu suất AI và kết nối realtime |
