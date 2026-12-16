# ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE NGÂN SÁCH (BUDGET MANAGEMENT) — HỆ THỐNG FINORA

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW)

Module **Ngân sách** được thiết kế đóng vai trò như một **"Huấn luyện viên kỷ luật tài chính cá nhân"** với 3 nguyên tắc trải nghiệm cốt lõi:
1. **Nhận thức tức thì (Glanceable Awareness)**: Người dùng chỉ cần nhìn lướt trong 3 giây là biết chính xác mình đang an toàn hay sắp vượt hạn mức nhờ mã màu trực quan (Xanh / Cam / Đỏ).
2. **Chỉ dẫn hành động thực tế (Actionable Insights)**: Không chỉ hiển thị con số khô khan, hệ thống đưa ra con số gợi ý thiết thực: *"Mỗi ngày còn lại bạn chỉ nên tiêu tối đa bao nhiêu tiền?"*.
3. **Cộng dồn thông minh (Seamless Rollover)**: Thưởng cho người tiết kiệm và nhắc nhở người bội chi qua từng kỳ một cách tự động và minh bạch.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Thanh Điều Hướng Chính (Bottom Nav)]
               │
               ▼
   [MÀN HÌNH 1: TỔNG QUAN & DANH SÁCH NGÂN SÁCH]
         │                              │
         ├────────────────────────┐     └───────────────────────┐
         ▼                        ▼                             ▼
[Nút "+ Tạo ngân sách"]     [Click vào 1 Card]           [Tabs Bộ Lọc Ví]
         │                        │                             │
         ▼                        ▼                             ▼
   [MÀN HÌNH 2:               [MÀN HÌNH 3:               Lọc ngân sách theo
   MODAL TẠO MỚI]             CHI TIẾT TIẾN ĐỘ]          Ví Cá Nhân / Ví Chung
                                  │
                                  ├─► [Nút "Chỉnh sửa"] ──► Màn hình cập nhật
                                  ├─► [Nút "Đổi kỳ"] ────► Modal chốt kỳ sớm
                                  └─► [Xem Lịch sử] ─────► Lướt lại các tháng trước
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & GIAO DIỆN (WIREFRAMES)

### 3.1. MÀN HÌNH 1: TỔNG QUAN & DANH SÁCH NGÂN SÁCH (BUDGET OVERVIEW)
* **Mục đích**: Hiển thị tổng hạn mức chi tiêu trong kỳ của tất cả các danh mục và danh sách tiến độ từng mục tiêu.

```text
┌──────────────────────────────────────────────────────────────────┐
│  FINORA                        [🔔 Thông báo]   [👤 Avatar]      │
├──────────────────────────────────────────────────────────────────┤
│  Ví áp dụng:  [ (●) Tất cả các ví   ( ) Cá nhân   ( ) Gia đình ] │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 📊 TỔNG NGÂN SÁCH THÁNG 10/2026                            │  │
│  │                                                            │  │
│  │  Hạn mức: 15.000.000 ₫         Đã tiêu: 10.200.000 ₫       │  │
│  │  Còn lại:  4.800.000 ₫         Tiến độ: 68.0% (Còn 13 ngày)│  │
│  │                                                            │  │
│  │  [=============================>------------] 🟢 An toàn   │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  MỤC TIÊU CHI TIÊU                           [ + Tạo ngân sách ] │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 🍔 Ăn uống & Tiệc tùng (Tháng)                  🟢 70%     │  │
│  │    Hạn mức: 5.000.000 ₫   ·   Đã chi: 3.500.000 ₫          │  │
│  │    Còn lại: 1.500.000 ₫ (Rollover: +200.000 ₫)             │  │
│  │    [======================>---------]                      │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 🛍️ Mua sắm & Thời trang (Tháng)                 🟡 85%     │  │
│  │    Hạn mức: 2.000.000 ₫   ·   Đã chi: 1.700.000 ₫          │  │
│  │    Còn lại:   300.000 ₫   ·   ⚠️ Sắp chạm trần             │  │
│  │    [===========================>----]                      │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ ☕ Cà phê & Gặp gỡ (Tuần)                       🔴 120%    │  │
│  │    Hạn mức: 1.000.000 ₫   ·   Đã chi: 1.200.000 ₫          │  │
│  │    Bội chi:  -200.000 ₫   ·   🚨 ĐÃ VƯỢT HẠN MỨC!          │  │
│  │    [================================!]                     │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.2. MÀN HÌNH 2: MODAL THIẾT LẬP / TẠO MỚI NGÂN SÁCH (CREATE / EDIT)
* **Mục đích**: Nhập các thông số để thiết lập hạn mức kiểm soát chi tiêu.

```text
┌──────────────────────────────────────────────────────────────────┐
│  THIẾT LẬP NGÂN SÁCH MỚI                                     [X] │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. Chọn Ví chi tiêu:                                            │
│     [ Ví Cá Nhân (VND)                                       ▼ ] │
│                                                                  │
│  2. Chọn Danh mục chi tiêu:                                      │
│     [ 🍔 Ăn uống                                             ▼ ] │
│     *(Lưu ý: Chỉ áp dụng cho danh mục Chi tiêu - EXPENSE)*        │
│                                                                  │
│  3. Hạn mức chi tiêu mong muốn:                                  │
│     ┌─────────────────────────────────────────────────────────┐  │
│     │  5.000.000                                          VND │  │
│     └─────────────────────────────────────────────────────────┘  │
│                                                                  │
│  4. Chu kỳ ngân sách:                                            │
│     [  Theo Tuần  ]     [● Theo Tháng ]     [  Theo Năm   ]      │
│                                                                  │
│  5. Ngày bắt đầu áp dụng:                                        │
│     [ 📅 2026-10-01                                          ]   │
│                                                                  │
│  6. Cơ chế cộng dồn sang chu kỳ sau (Rollover):                  │
│     ┌─────────────────────────────────────────────────────────┐  │
│     │  🔄 Bật tính năng Rollover                    [ BẬT ● ] │  │
│     │  -----------------------------------------------------  │  │
│     │  • Tiết kiệm được: Tiền thừa tháng này cộng vào tháng sau│  │
│     │  • Bị bội chi: Tháng sau sẽ bị trừ bớt hạn mức bù lại.   │  │
│     └─────────────────────────────────────────────────────────┘  │
│                                                                  │
│             [ Hủy bỏ ]              [ Lưu ngân sách ]            │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.3. MÀN HÌNH 3: CHI TIẾT TIẾN ĐỘ & TRỢ LÝ CHI TIÊU HẰNG NGÀY
* **Mục đích**: Xem phân tích chuyên sâu cho một mục tiêu ngân sách cụ thể, nhận chỉ dẫn thông minh về số tiền được tiêu mỗi ngày.

```text
┌──────────────────────────────────────────────────────────────────┐
│  ← Quay lại                ĂN UỐNG & TIỆC TÙNG       [⚙️ Cài đặt] │
├──────────────────────────────────────────────────────────────────┤
│  Kỳ chi tiêu: 01/10/2026 → 31/10/2026  ·  Còn lại: 13 ngày       │
│                                                                  │
│                     ┌───────────────────────┐                    │
│                     │       ĐÃ CHI TIÊU     │                    │
│                     │      3.900.000 ₫      │                    │
│                     │       (75.0 %)        │                    │
│                     └───────────────────────┘                    │
│                     [====================>--]                    │
│                                                                  │
│  ┌──────────────────────────┬─────────────────────────────────┐  │
│  │ HẠN MỨC KHẢ DỤNG THỰC TẾ │ SỐ TIỀN CÒN ĐƯỢC PHÉP CHI       │  │
│  │       5.200.000 ₫        │           1.300.000 ₫           │  │
│  │ (Gốc 5M + Thừa tháng cũ) │ (Trạng thái: 🟢 An toàn)        │  │
│  └──────────────────────────┴─────────────────────────────────┘  │
│                                                                  │
│  💡 TRỢ LÝ THÔNG MINH (SMART DAILY BUDGET):                      │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ "Trong 13 ngày còn lại của tháng, mỗi ngày bạn chỉ nên     │  │
│  │  tiêu tối đa:                                              │  │
│  │                 👉  100.000 ₫ / ngày                       │  │
│  │  để kết thúc tháng mà vẫn đạt mục tiêu tiết kiệm!"         │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  📜 LỊCH SỬ CÁC CHU KỲ TRƯỚC                                     │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ • Tháng 09/2026: Chi 4.800.000 ₫ / 5.000.000 ₫             │  │
│  │   Tiết kiệm được: +200.000 ₫ ➔ Đã cộng dồn vào tháng này   │  │
│  │ ---------------------------------------------------------- │  │
│  │ • Tháng 08/2026: Chi 5.100.000 ₫ / 5.000.000 ₫             │  │
│  │   Bội chi: -100.000 ₫ ➔ Đã khấu trừ vào tháng 09           │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│        [ 🔄 Chốt kỳ sang kỳ mới ngay ]       [ ✏️ Sửa hạn mức ]   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. QUY TẮC MÃ MÀU TRỰC QUAN (COLOR CODES & THRESHOLDS)

Hệ thống giao diện tự động cập nhật mã màu trạng thái dựa trên tỷ lệ `percentage` tính toán từ Backend:

| Ngưỡng phần trăm | Tên trạng thái | Mã màu UI | Icon | Trải nghiệm & Hành động của Hệ thống |
| :---: | :---: | :---: | :---: | :--- |
| **0% – 79.9%** | `SAFE` | Xanh lá (`#10B981`) | 🟢 | An tâm chi tiêu bình thường. |
| **80% – 99.9%** | `WARNING` | Vàng cam (`#F59E0B`) | 🟡 | Bắn thông báo đẩy Socket.IO: *"Bạn đã tiêu hết 80% ngân sách rồi!"*. |
| **≥ 100%** | `EXCEEDED` | Đỏ báo động (`#EF4444`) | 🔴 | Bắn thông báo khẩn cấp: *"Bội chi ngân sách! Cần cắt giảm chi tiêu"*. |

---

## 5. MAPPING DỮ LIỆU GIỮA GIAO DIỆN & BACKEND APIS

| Thành phần trên Màn hình | Trường dữ liệu Backend | API Endpoint tương ứng |
| :--- | :--- | :--- |
| **Thanh tiến độ (%)** | `percentage` | `GET /api/v1/budgets/:id/status` |
| **Hạn mức thực tế** | `effectiveLimit` | `limitAmount + rolloverAmount` |
| **Số tiền còn lại** | `remainingAmount` | `effectiveLimit - spentAmount` |
| **Gợi ý chi mỗi ngày** | `dailyBudgetRemaining` | `remainingAmount / daysRemaining` |
| **Số ngày còn lại** | `daysRemaining` | Số ngày từ hôm nay đến `endDate` |
| **Cộng dồn kỳ trước** | `rolloverAmount` | Trích xuất từ bản ghi `budget_periods` |
| **Danh sách ngân sách** | `items[]`, `pagination` | `GET /api/v1/budgets` (Phân trang chuẩn) |
| **Nút "Chốt kỳ ngay"** | Payload cập nhật | `POST /api/v1/budgets/:id/reset-period` |
| **Nút "Tạo mới"** | `CreateBudgetDto` | `POST /api/v1/budgets` |

---

## 6. KỊCH BẢN THỜI GIAN THỰC (REALTIME USER JOURNEY)

### Kịch bản 1: Người dùng chi tiêu hằng ngày
1. Người dùng quét mã trả tiền ăn trưa **65.000 ₫** và lưu giao dịch vào FINORA.
2. Ngay lập tức, thẻ ngân sách **Ăn uống** trên màn hình chính tự động nhảy số tiền `spentAmount` từ `3.900.000 ₫` lên `3.965.000 ₫`.
3. Số tiền còn lại giảm xuống `1.235.000 ₫`. Chỉ số gợi ý chi tiêu mỗi ngày tự động tính toán lại thành `95.000 ₫/ngày`.

### Kịch bản 2: Khi khoản chi chạm mốc cảnh báo 80%
1. Khoản chi mới làm tổng chi vượt mốc **80%** hạn mức tháng.
2. Backend tự động kích hoạt Socket.IO bắn pop-up thông báo đến điện thoại:
   - *🔔 "Cảnh báo ngân sách: Danh mục Ăn uống đã sử dụng 80.5% hạn mức tháng 10!"*
3. Trên màn hình Dashboard, thẻ Ăn uống tự động đổi từ màu **Xanh** sang **Vàng cam**.

### Kịch bản 3: Chuyển giao nửa đêm (Midnight Scheduler)
1. Lúc 00:00:00 ngày **01/11/2026**:
2. Cron job ngầm `BudgetPeriodScheduler` tự động thức dậy, đóng kỳ tháng 10, tính toán khoản dư thừa **+1.235.000 ₫**.
3. Hệ thống tạo kỳ tháng 11 mới toanh với:
   - `limitAmount = 5.000.000 ₫`
   - `rolloverAmount = +1.235.000 ₫`
   - `effectiveLimit = 6.235.000 ₫`
4. Sáng ngày 01/11, người dùng mở app lên: Thẻ ngân sách đã được làm mới hoàn toàn với hạn mức tăng thêm do tháng trước tiết kiệm xuất sắc.
