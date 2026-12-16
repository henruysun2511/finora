# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: GIAO DỊCH THU - CHI, CHUYỂN TIỀN & QUÉT HÓA ĐƠN OCR (TRANSACTIONS & TRANSFERS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Tinh tế, Zero-Friction, Thao tác 3-5 giây)*
*Căn cứ kỹ thuật: Modules `transactions`, `transfers`, `recurring-transactions` (`finora_be`), Flutter App (`finora_mb`), `device-preview/screens/transactions`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & TRIẾT LÝ UX

Module **Giao dịch (Transactions)** là trái tim vận hành của hệ sinh thái FINORA. Mọi sự thay đổi về số dư trong Ví/Tài khoản, tiến độ thực hiện Ngân sách hay các biểu đồ phân tích trên Dashboard đều được thúc đẩy trực tiếp từ dòng dữ liệu giao dịch này.

```
                    ┌──────────────────────────────────────────────┐
                    │            DÒNG DỮ LIỆU GIAO DỊCH            │
                    └──────────────────────┬───────────────────────┘
                                           │
         ┌─────────────────────────────────┼─────────────────────────────────┐
         ▼                                 ▼                                 ▼
   [ CHI TIÊU ]                      [ THU NHẬP ]                     [ CHUYỂN TIỀN ]
 (Expense: Trừ tiền)              (Income: Cộng tiền)            (Transfer: Chuyển nội bộ)
         │                                 │                                 │
         ▼                                 ▼                                 ▼
[ Trừ ví & Tăng chi tiêu ngân sách ] [ Tăng ví & Ghi nhận thu nhập ] [ Trừ nguồn A, cộng nguồn B ]
```

### 3 Nguyên tắc trải nghiệm cốt lõi (Zero-Friction):
1. **Quy tắc 3-5 giây (Zero-Friction Fast Logging):**
   - Người dùng thường nản lòng nếu form ghi chép quá dài. Màn hình thêm giao dịch ưu tiên hiển thị bàn phím số tài chính lớn (Financial Number Pad), gợi ý danh mục thường dùng và tự động điền ví mặc định.
2. **Hỗ trợ Quét hóa đơn thông minh (Smart OCR Scan):**
   - Tích hợp tính năng chụp/quét hóa đơn mua hàng. Trí tuệ nhân tạo tự động bóc tách số tiền tổng cộng, ngày giờ, tên đơn vị phát hành (như WinMart, Highlands, Shopee) và gợi ý danh mục tương ứng.
3. **Phân nhóm Sổ giao dịch trực quan theo thời gian (Daily Grid Layout):**
   - Danh sách giao dịch gom nhóm theo từng ngày phát sinh (`transactions/daily-grid`), hiển thị tổng thu/chi trong ngày và số dư ròng cuối ngày giúp người dùng nắm bắt nhịp chi tiêu một cách tự nhiên.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Trang chủ / Sổ giao dịch]
              │
              ├──► [Nút (+) Nổi bật ở Navigation Bar] ──► [Màn hình 1: Ghi chép giao dịch nhanh (Add Transaction)]
              │                                                │
              │                                                ├──► [Tab: CHI TIÊU (Expense)]
              │                                                ├──► [Tab: THU NHẬP (Income)]
              │                                                ├──► [Tab: CHUYỂN KHOẢN (Transfer)]
              │                                                └──► [Banner: Quét hóa đơn OCR] ──► [Màn hình 4: Camera Scan Receipt]
              │
              ├──► [Màn hình 2: Sổ giao dịch dạng lưới theo ngày (Daily Transaction Grid)]
              │          │
              │          ├──► [Bộ lọc: Tháng/Năm, Ví, Tài khoản, Danh mục]
              │          │
              │          └──► [Chạm vào một giao dịch] ──► [Màn hình 3: Chi tiết giao dịch (Transaction Detail)]
              │                                                │
              │                                                ├──► [Chỉnh sửa giao dịch (Pessimistic Lock hoàn tác số dư)]
              │                                                └──► [Xóa giao dịch (Soft Delete & Revert Balance)]
              │
              └──► [Màn hình 5: Quản lý Giao dịch định kỳ (Recurring Transactions)]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Ghi chép giao dịch nhanh (Add Transaction Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/transactions/add-manual.html`*

```text
+-------------------------------------------------------------+
| [< Hủy]                 Thêm giao dịch             [Lưu ✓]  |
+-------------------------------------------------------------+
|                                                             |
|         (•) CHI TIÊU       ( ) THU NHẬP       ( ) CHUYỂN    |
|                                                             |
|   +-----------------------------------------------------+   |
|   | ₫                    - 125,000                      |   |
|   |                   VND (Đồng Việt Nam)               |   |
|   +-----------------------------------------------------+   |
|                                                             |
|   [📷 Quét hóa đơn tự động bằng AI / Camera               ] |
|                                                             |
| DANH MỤC CHI TIÊU (*)                      [Xem tất cả >]   |
| +----------+  +----------+  +----------+  +----------+      |
| | 🍜 Ăn uống|  | 🛒 Đi chợ|  | ☕ Cà phê |  | 🛵 Xăng xe|      |
| +----------+  +----------+  +----------+  +----------+      |
|                                                             |
| THÔNG TIN CHI TIẾT:                                         |
| [🏛 Tài khoản nguồn: Vietcombank Digibank (•••• 6789)    ▼] |
| [📅 Thời gian:       Hôm nay, 12:45                       ] |
| [📝 Ghi chú:         Cơm trưa văn phòng cùng đồng nghiệp  ] |
| [👥 Chi tiêu cùng:   Chọn bạn bè / Chia tiền (Tùy chọn)   ] |
|                                                             |
| +---------------------------------------------------------+ |
| |        1        |        2        |        3        | ⌫ | |
| |-----------------+-----------------+-----------------+---| |
| |        4        |        5        |        6        | + | |
| |-----------------+-----------------+-----------------+---| |
| |        7        |        8        |        9        | - | |
| |-----------------+-----------------+-----------------+---| |
| |       000       |        0        |        .        | ✓ | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

#### Nếu chuyển sang Tab `[ (•) CHUYỂN ]` (Transfer Screen):
```text
+-------------------------------------------------------------+
| [ ( ) CHI TIÊU ]         [ ( ) THU NHẬP ]    [ (•) CHUYỂN ] |
+-------------------------------------------------------------+
| Số tiền chuyển:                                             |
| [ ₫ 2,000,000 VND                                         ] |
|                                                             |
| Từ tài khoản nguồn (Chuyển đi):                             |
| [ 🏛 Vietcombank Digibank (Số dư: ₫ 35,000,000)          ▼ ] |
|                             │                               |
|                             ▼ [ ⇅ Hoán đổi tài khoản ]      |
| Đến tài khoản đích (Nhận tiền):                             |
| [ 📱 Ví MoMo Family       (Số dư: ₫  2,220,000)          ▼ ] |
|                                                             |
| Phí chuyển tiền (Nếu có):                                   |
| [ ₫ 0 VND                                                 ] |
|                                                             |
| Ghi chú:                                                    |
| [ Nạp tiền ví MoMo để đi siêu thị cuối tuần                ] |
|                                                             |
| +---------------------------------------------------------+ |
| |                 [ XÁC NHẬN CHUYỂN TIỀN ]                | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Sổ giao dịch dạng lưới theo ngày (Daily Transaction Grid)
*File nguồn mẫu: `static-ui/device-preview/screens/transactions/list.html`*

```text
+-------------------------------------------------------------+
| [Avatar] Sổ giao dịch                       [🔍] [⚙ Bộ lọc] |
+-------------------------------------------------------------+
| [<]                    Tháng 10, 2026                    [>] |
| ----------------------------------------------------------- |
| Tổng thu: +₫ 28,500,000  | Tổng chi: -₫ 12,450,000          |
| Thặng dư ròng tháng:     +₫ 16,050,000 VND                  |
+-------------------------------------------------------------+
| Bộ lọc nhanh: [Tất cả ví ▼] [Tất cả danh mục ▼]             |
|                                                             |
| HÔM NAY - 21/10/2026                     Thu:          ₫ 0  |
|                                          Chi: -₫   175,000  |
| ----------------------------------------------------------- |
| [🍜] Phở bò Cầu Giấy              - ₫  50,000               |
|      Ăn uống • Vietcombank Digibank (12:30)                 |
|                                                             |
| [☕] Highlands Coffee             - ₫ 125,000               |
|      Gặp gỡ khách hàng • Ví MoMo (09:15)                    |
|                                                             |
| HÔM QUA - 20/10/2026                     Thu: +₫ 25,000,000 |
|                                          Chi: -₫    85,000  |
| ----------------------------------------------------------- |
| [💵] Nhận lương công ty FSI       + ₫ 25,000,000            |
|      Lương thưởng • Vietcombank Digibank (17:00)            |
|                                                             |
| [🛵] Đổ xăng Petrolimex            - ₫    85,000            |
|      Di chuyển • Tiền mặt ví da (08:00)                     |
+-------------------------------------------------------------+
| [Home]       [Budgets]       (*) [Wallets]       [Profile]  |
+-------------------------------------------------------------+
```

---

### Màn hình 3: Chi tiết & Thao tác giao dịch (Transaction Detail Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/transactions/detail.html`*

```text
+-------------------------------------------------------------+
| [< Trở lại]             Chi tiết giao dịch       [Sửa] [🗑️] |
+-------------------------------------------------------------+
|                          [ 🍜 ]                             |
|                      Ăn uống & Nhà hàng                     |
|                                                             |
|                       - ₫ 125,000 VND                       |
|                                                             |
|          Trạng thái: Đã hoàn tất • Loại: Chi tiêu           |
+-------------------------------------------------------------+
| THÔNG TIN CHI TIẾT:                                         |
| • Nguồn tiền:         Vietcombank Digibank (•••• 6789)      |
| • Ví quản lý:         Chi tiêu cá nhân                      |
| • Ngày giờ:           Thứ Ba, 21/10/2026 - 12:45            |
| • Ghi chú:            Cơm trưa văn phòng cùng đồng nghiệp   |
| • Hóa đơn đính kèm:   [Ảnh hóa đơn_21102026.jpg (Xem)]      |
+-------------------------------------------------------------+
| ẢNH HƯỞNG TÀI CHÍNH:                                        |
| • Đã tính vào ngân sách: [Ăn uống tháng 10 (Đạt 62%)]       |
| • Số dư tài khoản VCB sau GD: ₫ 34,875,000 VND              |
+-------------------------------------------------------------+
|                   [ ⇄ Chuyển sang Chia tiền nhóm ]          |
+-------------------------------------------------------------+
```

---

### Màn hình 4: Quét hóa đơn AI/OCR (Smart Receipt Scanner)
*File nguồn mẫu: `static-ui/device-preview/screens/transactions/scan-receipt.html`*

```text
+-------------------------------------------------------------+
| [x Đóng]             Quét hóa đơn thông minh          [Flash] |
+-------------------------------------------------------------+
|                                                             |
|     + - - - - - - - - - - - - - - - - - - - - - - - - +     |
|     |     [     Khung căn chỉnh hóa đơn     ]         |     |
|     |                                                 |     |
|     |        Giữ máy ảnh song song với hóa đơn        |     |
|     |                                                 |     |
|     + - - - - - - - - - - - - - - - - - - - - - - - - +     |
|                                                             |
| KẾT QUẢ NHẬN DIỆN TỰ ĐỘNG (AI OCR PREVIEW):                 |
| +---------------------------------------------------------+ |
| | Đơn vị:  Siêu thị WinMart+ Thăng Long                   | |
| | Ngày:    21/10/2026 - 11:20                             | |
| | Tổng tiền: ₫ 342,000 VND                                | |
| | Gợi ý danh mục: [🛒 Đi chợ / Siêu thị (Độ khớp 98%)]    | |
| +---------------------------------------------------------+ |
|                                                             |
|       [ Thư viện ảnh ]        ( ◉ CHỤP )        [ Nhập tay ] |
+-------------------------------------------------------------+
```

---

## 4. QUY CHUẨN THỊ GIÁC & MÀU SẮC DÒNG TIỀN (FINANCIAL STYLING)

| Loại giao dịch | Chiều biến động | Màu sắc hiển thị | Biểu tượng tiền tệ | Ý nghĩa |
| :--- | :---: | :---: | :---: | :--- |
| **Chi tiêu (EXPENSE)** | Trừ tiền | `#EF4444` (Đỏ rực / Crimson) | `- ₫ 125,000` | Dòng tiền đi ra khỏi tài khoản |
| **Thu nhập (INCOME)** | Cộng tiền | `#10B981` (Xanh lục / Emerald) | `+ ₫ 25,000,000` | Dòng tiền đi vào tài khoản |
| **Chuyển khoản (TRANSFER)** | Cân bằng | `#0072D5` (Xanh dương / Blue) | `⇄ ₫ 2,000,000` | Luân chuyển nội bộ giữa 2 tài khoản |
| **Giao dịch định kỳ** | Tự động | `#8B5CF6` (Tím nhạt / Purple) | `🔄 ₫ 500,000` | Chi phí lặp lại theo chu kỳ |

---

## 5. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be`)

### 5.1. Nhóm API Giao dịch (`/api/v1/transactions`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Body / Query Params | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Tạo giao dịch Thu / Chi | `POST` | `/transactions` | `CreateTransactionDto` (`accountId`, `categoryId`, `amount`, `type`, `spentAt`, `note`, `receiptUrl`) | `TransactionResponseDto` (201 Created) |
| Lấy sổ giao dịch gom theo ngày | `GET` | `/transactions/daily-grid` | `DailyTransactionGridQueryDto` (`month`, `year`, `walletId`, `accountId`, `categoryId`, `type`) | `DailyTransactionGridResponseDto` |
| Xem chi tiết giao dịch | `GET` | `/transactions/:id` | `id` (UUID) | `TransactionResponseDto` |
| Sửa thông tin giao dịch | `PUT` | `/transactions/:id` | `UpdateTransactionDto` (`amount`, `spentAt`, `categoryId`, `note`) | `TransactionResponseDto` (Pessimistic Lock) |
| Xóa giao dịch | `DELETE`| `/transactions/:id` | `id` (UUID) | Status `200 OK` (Tự động hoàn số dư) |

### 5.2. Nhóm API Chuyển tiền nội bộ (`/api/v1/transfers`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Body / Query Params | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Chuyển tiền giữa 2 tài khoản | `POST` | `/transfers` | `CreateTransferDto` (`fromAccountId`, `toAccountId`, `amount`, `fee`, `transferAt`, `note`) | `TransferResponseDto` |
| Xem trước tỷ giá quy đổi | `POST` | `/transfers/convert-preview` | `ConvertCurrencyDto` (`fromCurrency`, `toCurrency`, `amount`) | `ConvertPreviewResponseDto` |
| Danh sách lịch sử chuyển tiền | `GET` | `/transfers` | `TransferQueryDto` (`page`, `limit`, `accountId`) | `TransferResponseDto[]` |

---

## 6. XỬ LÝ TOÀN VẸN DỮ LIỆU & NGOẠI LỆ NGHIỆP VỤ

1. **Cơ chế Khóa chống xung đột (Pessimistic Lock):**
   - Khi tạo hoặc cập nhật giao dịch, Backend áp dụng khóa hàng cơ sở dữ liệu trên bảng `accounts` để đảm bảo số dư không bị sai lệch trong môi trường đa luồng hoặc khi nhiều thành viên ví chung cùng thao tác đồng thời.
2. **Quy tắc Kiểm tra số dư khả dụng:**
   - Đối với tài khoản Tiền mặt và Ngân hàng (`CASH`, `BANK`), hệ thống cảnh báo hoặc chặn tạo khoản chi nếu số tiền chi tiêu vượt quá số dư hiện có.
   - Đối với thẻ Tín dụng (`CREDIT`), cho phép số dư âm trong giới hạn hạn mức tín dụng đã đăng ký.
3. **Hoàn tác số dư khi Xóa giao dịch:**
   - Xóa một khoản **Chi tiêu (EXPENSE)**: Hệ thống tự động hoàn lại tiền vào tài khoản nguồn và giảm trừ số tiền đã tiêu trong Ngân sách.
   - Xóa một khoản **Thu nhập (INCOME)**: Hệ thống tự động thu hồi số tiền khỏi tài khoản nguồn.
