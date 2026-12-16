# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: CHIA TIỀN NHÓM & QUẢN LÝ CÔNG NỢ (SPLIT EXPENSES & LOANS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Văn minh, Tế nhị, Minh bạch, Tích hợp VietQR)*
*Căn cứ kỹ thuật: Modules `split-expenses`, `friends`, `loans` (`finora_be`), `device-preview/screens/loans` & `social`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & TRIẾT LÝ TÀI CHÍNH XÃ HỘI (SOCIAL FINANCE)

Một trong những rào cản tế nhị nhất của người trẻ khi đi ăn uống, du lịch cùng bạn bè hay thuê nhà trọ chung chính là việc **chia tiền và nhắc nợ**. Finora giải quyết triệt để bài toán này bằng cách biến việc chia tiền thành một trải nghiệm công nghệ văn minh, minh bạch và không gây khó xử:

```
[ GIAO DỊCH CHI TIÊU GỐC ] ──► (VD: Ăn lẩu Haidilao ₫ 1,200,000 do Bạn thanh toán trước)
             │
             ├──► [ KÍCH HOẠT CHIA TIỀN (SPLIT EXPENSE) ]
             │           │
             │           ├── (•) Chia đều (EQUAL): 4 người, mỗi người ₫ 300,000
             │           ├── ( ) Chia theo thực tế (CUSTOM): Người uống bia trả thêm
             │           └── ( ) Chia theo phần trăm (PERCENTAGE)
             │
             ├──► [ GỬI THÔNG BÁO XÁC NHẬN CHO BẠN BÈ ]
             │           │
             │           └── Bạn bè nhận tin nhắn thông báo & bấm [Đồng ý] / [Đề xuất sửa]
             │
             └──► [ TỰ ĐỘNG CHUYỂN THÀNH SỔ CÔNG NỢ (LOANS) ]
                         │
                         ├── Tạo mã VietQR chuyển khoản nhanh 1 chạm
                         └── Nhắc nợ thông minh, lịch thiệp
```

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Chi tiết Giao dịch / Tab Xã hội]
              │
              ├──► [Màn hình 1: Tạo phiên chia tiền (Create Split Expense)]
              │          │
              │          ├──► [Chọn danh sách Bạn bè tham gia]
              │          ├──► [Chọn chế độ chia: EQUAL / CUSTOM / PERCENTAGE]
              │          └──► [Gửi yêu cầu chia tiền]
              │
              ├──► [Màn hình 2: Danh sách Phiên chia tiền của tôi (My Splits)]
              │          │
              │          ├──► [Tab: Tôi là Người tạo (Chờ bạn bè xác nhận)]
              │          └──► [Tab: Tôi là Người tham gia (Cần trả / Xác nhận)]
              │
              └──► [Màn hình 3: Sổ quản lý Vay & Nợ (Loans & Debts Management)]
                         │
                         ├──► [Thống kê 2 chiều: Tôi cho vay ⟷ Tôi đi vay]
                         ├──► [Màn hình 4: Chi tiết khoản nợ & Lịch sử trả nợ (Loan Detail)]
                         └──► [Modal Ghi nhận thanh toán trả nợ từng phần (Loan Payment)]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Tạo phiên chia tiền (Create Split Expense Screen)

```text
+-------------------------------------------------------------+
| [< Trở lại]             Chia tiền hóa đơn            [Gửi ✈] |
+-------------------------------------------------------------+
| HÓA ĐƠN GỐC:                                                |
| [🍲] Lẩu Haidilao Landmark 81                               |
| Tổng số tiền: ₫ 1,200,000 VND (Bạn đã thanh toán toàn bộ)    |
|                                                             |
| CHẾ ĐỘ CHIA TIỀN (*):                                       |
| [ (•) CHIA ĐỀU (EQUAL) ]  [ ( ) TÙY CHỌN ]  [ ( ) THEO % ]  |
|                                                             |
| DANH SÁCH THÀNH VIÊN THAM GIA (4 người):      [ + Thêm bạn ]|
| +---------------------------------------------------------+ |
| | [Avatar] Bạn (Chủ chi)               ₫ 300,000  (Đã trả)| |
| |                                                         | |
| | [Avatar] Trần Thị B                  ₫ 300,000  [Cần thu| |
| |          tranthib@gmail.com                             | |
| |                                                         | |
| | [Avatar] Lê Hoàng C                  ₫ 300,000  [Cần thu| |
| |          lehoangc@gmail.com                             | |
| |                                                         | |
| | [Avatar] Nguyễn Văn D                ₫ 300,000  [Cần thu| |
| |          nguyenvand@gmail.com                           | |
| +---------------------------------------------------------+ |
|                                                             |
| TỔNG KẾT:                                                   |
| • Phần của bạn:       ₫ 300,000 VND                         |
| • Cần thu lại từ bạn: ₫ 900,000 VND                         |
|                                                             |
| [✓] Tự động tạo nhắc nợ khi bạn bè xác nhận                 |
|                                                             |
| +---------------------------------------------------------+ |
| |                 [ GỬI YÊU CẦU CHIA TIỀN ]               | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Sổ quản lý Vay & Nợ (Loans & Debts Overview)
*File nguồn mẫu: `static-ui/device-preview/screens/loans/list.html`*

```text
+-------------------------------------------------------------+
| [Avatar] Sổ nợ & Cho vay                           [ + Tạo ]|
+-------------------------------------------------------------+
|                                                             |
| +---------------------------+ +---------------------------+ |
| | 🟢 BẠN BÈ NỢ TÔI          | | 🔴 TÔI ĐANG NỢ            | |
| | ₫ 4,500,000 VND           | | ₫ 1,200,000 VND           | |
| | 3 Khoản cho vay           | | 1 Khoản cần trả           | |
| +---------------------------+ +---------------------------+ |
|                                                             |
|   (•) Bạn bè nợ tôi (3)              ( ) Tôi đang nợ (1)    |
|                                                             |
| DANH SÁCH KHOẢN CẦN THU HỒI:                                |
|                                                             |
| +---------------------------------------------------------+ |
| | [Avatar] Trần Thị B                       ₫   300,000   | |
| | 🍲 Chia tiền Lẩu Haidilao                 Đến hạn: Hôm nay|
| | Trạng thái: Chờ thanh toán                 [ Nhắc nợ 🔔 ]| |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [Avatar] Hoàng Minh (Bạn thân)          ₫ 4,000,000     | |
| | 📱 Cho mượn mua điện thoại mới            Hạn: 30/10/2026 | |
| | Đã trả: ₫ 1,000,000 / 5,000,000 (20%)     [ Xem mã QR > ]| |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [Avatar] Lê Hoàng C                       ₫   200,000   | |
| | ☕ Tiền vé xem phim CGV                   Quá hạn 2 ngày  |
| |                                            [ Nhắc nợ 🔔 ]| |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 3: Chi tiết Khoản nợ & Thanh toán VietQR (Loan Detail & QR Payment)
*File nguồn mẫu: `static-ui/device-preview/screens/loans/detail.html`*

```text
+-------------------------------------------------------------+
| [< Trở lại]             Chi tiết khoản nợ           [ ⚙ Sửa ]|
+-------------------------------------------------------------+
|                                                             |
|                    [Avatar Bạn Trần Thị B]                  |
|                         TRẦN THỊ B                          |
|                       ₫ 300,000 VND                         |
|                                                             |
|         Trạng thái: Chưa thanh toán • Hạn: 21/10/2026       |
|                                                             |
|    [ 🔔 Gửi lời nhắc lịch thiệp ]    [ 💳 Tạo mã VietQR ]   |
+-------------------------------------------------------------+
| THÔNG TIN KHOẢN NỢ:                                         |
| • Nguồn gốc:          Phiên chia tiền #SPLIT-20261021       |
| • Giao dịch gốc:      Ăn lẩu Haidilao Landmark 81           |
| • Ngày tạo:           21/10/2026 - 13:00                    |
| • Ghi chú:            Tiền ăn lẩu 4 người                   |
+-------------------------------------------------------------+
| LỊCH SỬ THANH TOÁN (PAYMENTS):                              |
| [ Chưa có đợt thanh toán nào được ghi nhận ]                |
|                                                             |
| +---------------------------------------------------------+ |
| |              [ GHI NHẬN ĐÃ NHẬN ĐƯỢC TIỀN ]             | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

## 4. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be`)

### 4.1. Nhóm API Chia tiền nhóm (`/api/v1/splits` & `/api/v1/transactions/:id/splits`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Mở phiên chia tiền từ giao dịch | `POST` | `/transactions/:transactionId/splits` | `CreateSplitDto` (`type: EQUAL/CUSTOM`, `participants: [{userId, amount}]`) | `SplitResponseDto` (201 Created) |
| Lấy danh sách phiên chia tiền | `GET` | `/splits/me` | `SplitQueryDto` (`role`, `status`, `page`, `limit`) | `SplitResponseDto[]` |
| Bạn bè phản hồi (Đồng ý/Từ chối) | `POST` | `/splits/:id/respond` | `RespondSplitDto` (`status: ACCEPTED / REJECTED`, `note`) | `SplitParticipantResponseDto` |
| Chủ phiên xác nhận chốt sổ | `POST` | `/splits/:id/confirm` | `id` (UUID) | `SplitResponseDto` (`status: CONFIRMED`) |

### 4.2. Nhóm API Quản lý Vay & Nợ (`/api/v1/loans`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Lấy danh sách khoản nợ / cho vay | `GET` | `/loans` | `LoanQueryDto` (`type`, `status`, `page`, `limit`) | `LoanResponseDto[]` |
| Xem tổng kết công nợ 2 chiều | `GET` | `/loans/summary` | - | `LoanSummaryResponseDto` (`totalLent`, `totalBorrowed`, `overdueCount`) |
| Xem chi tiết khoản nợ | `GET` | `/loans/:id` | `id` (UUID) | `LoanDetailResponseDto` |
| Tạo khoản nợ thủ công | `POST` | `/loans` | `CreateLoanDto` (`type`, `borrowerName`, `amount`, `dueDate`, `note`) | `LoanResponseDto` |
| Ghi nhận trả nợ từng phần | `POST` | `/loans/:id/payments` | `CreateLoanPaymentDto` (`amount`, `paymentDate`, `accountId`, `note`) | `LoanPaymentResponseDto` |
