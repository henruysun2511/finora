# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: QUẢN LÝ GIAO DỊCH ĐỊNH KỲ & GÓI ĐĂNG KÝ (RECURRING BILLS & SUBSCRIPTIONS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Tự động hóa, Lịch nhắc thông minh, Kiểm soát chi phí ngầm)*
*Căn cứ kỹ thuật: Module `recurring-transactions` (`finora_be`)*

---

## 1. TỔNG QUAN THIẾT KẾ & VAI TRÒ NGHIỆP VỤ

Trong kỷ nguyên số, một trong những nguyên nhân lớn nhất gây thất thoát tài chính chính là **"Chi phí ngầm định kỳ" (Zombie Subscriptions)** - những khoản tiền tự động trừ hàng tháng mà người dùng quên bẵng (Netflix, Spotify, iCloud, tiền trọ, cước mạng, bảo hiểm).
Module **Giao dịch định kỳ (Recurring Transactions)** của Finora giúp:
1. **Lên lịch thu - chi tự động:** Tự động tạo giao dịch vào ngày đến hạn hoặc gửi thông báo nhắc nhở trước 1-3 ngày.
2. **Quản lý trạng thái linh hoạt:** Người dùng có thể **Tạm dừng (`toggle-pause`)** hoặc **Kích hoạt chạy ngay (`execute-now`)** mà không cần đợi đến giờ Cronjob chạy ngầm.
3. **Thống kê tổng chi phí định kỳ cố định mỗi tháng:** Giúp tính toán trước số tiền "bắt buộc phải chi" để cân đối ngân sách sinh hoạt.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Cài đặt / Tab Giao dịch]
              │
              └──► [Màn hình 1: Danh sách Đăng ký & Chi phí Định kỳ (Recurring Rules List)]
                         │
                         ├──► [Card Tổng quan: Tổng chi phí cố định mỗi tháng]
                         │
                         ├──► [Filter: Đang chạy (Active) | Đang tạm dừng (Paused)]
                         │
                         ├──► [Nút (+) Tạo Lịch định kỳ mới] ──► [Màn hình 3: Form Tạo quy tắc định kỳ]
                         │
                         └──► [Chạm vào một Quy tắc] ──► [Màn hình 2: Chi tiết Quy tắc (Rule Detail)]
                                                               │
                                                               ├──► [Nút: Thực thi ngay lập tức (Execute Now)]
                                                               ├──► [Nút: Tạm dừng / Tiếp tục chạy (Toggle Pause)]
                                                               ├──► [Lịch sử các lần hệ thống đã tự động ghi chép]
                                                               └──► [Hủy bỏ / Xóa quy tắc]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Danh sách Chi phí Định kỳ (Recurring Rules List)

```text
+-------------------------------------------------------------+
| [<] Hóa đơn & Đăng ký định kỳ                       [+ Tạo] |
+-------------------------------------------------------------+
|                                                             |
| +---------------------------------------------------------+ |
| |  TỔNG CHI PHÍ CỐ ĐỊNH MỖI THÁNG                         | |
| |  ₫ 5,450,000 VND / Tháng                                | |
| |  -----------------------------------------------------  | |
| |  4 Khoản đang hoạt động           | 1 Khoản đang tạm dừng| |
| +---------------------------------------------------------+ |
|                                                             |
| SẮP ĐẾN HẠN TRONG TUẦN NÀY:                                 |
|                                                             |
| +---------------------------------------------------------+ |
| | [🏠] Tiền thuê nhà trọ                  ₫ 3,500,000 / T | |
| |      Đến hạn vào: Ngày 25 hàng tháng (Còn 4 ngày)         | |
| |      Ví nguồn: Vietcombank Digibank                       | |
| |      Trạng thái: [🟢 Đang bật]            [ ⚡ Chạy ngay ] | |
| +---------------------------------------------------------+ |
|                                                             |
| CÁC KHOẢN ĐỊNH KỲ KHÁC:                                     |
|                                                             |
| +---------------------------------------------------------+ |
| | [🎬] Netflix Premium 4K                   ₫   260,000 / T | |
| |      Đến hạn: Ngày 05 hàng tháng                          | |
| |      Ví nguồn: Thẻ tín dụng Techcombank                   | |
| |      Trạng thái: [🟢 Đang bật]            [ ⚡ Chạy ngay ] | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [🏋️] Phòng tập Gym California            ₫   650,000 / T | |
| |      Tạm dừng: Nghỉ hè tháng 10                           | |
| |      Trạng thái: [⏸️ Tạm dừng]           [ ▶️ Tiếp tục ] | |
| +---------------------------------------------------------+ |
|                                                             |
| + - - - - - - - - - - - - - - - - - - - - - - - - - - - - + |
| | [ + ] Thêm lịch thanh toán hóa đơn / đăng ký mới        | |
| + - - - - - - - - - - - - - - - - - - - - - - - - - - - - + |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Tạo / Sửa Quy tắc Định kỳ (Create Recurring Rule)

```text
+-------------------------------------------------------------+
| [x Hủy]               Thiết lập Giao dịch định kỳ   [Lưu ✓] |
+-------------------------------------------------------------+
| Tên khoản thanh toán (*):                                   |
| [ Tiền thuê căn hộ chung cư mini                         ]  |
|                                                             |
| Loại giao dịch:                                             |
| [ (•) Chi tiêu (EXPENSE) ]      [ ( ) Thu nhập (Lương...) ] |
|                                                             |
| Số tiền (*):                                                |
| [ ₫ 4,500,000 VND                                         ] |
|                                                             |
| Chu kỳ lặp lại (*):                                         |
| [ Hàng tháng (Monthly)                                  ▼ ] |
| (Tùy chọn: Hàng ngày, Hàng tuần, Hàng tháng, Hàng năm)      |
|                                                             |
| Ngày thanh toán trong kỳ:                                   |
| [ Ngày 28 hàng tháng                                    ▼ ] |
|                                                             |
| Tài khoản nguồn chi trả (*):                                |
| [ 🏛 Vietcombank Digibank (•••• 6789)                   ▼ ] |
|                                                             |
| Danh mục:                                                   |
| [ 🏠 Nhà cửa & Thuê trọ                                 ▼ ] |
|                                                             |
| Cài đặt nâng cao:                                           |
| [✓] Tự động ghi chép vào sổ khi đến ngày                    |
| [✓] Gửi thông báo nhắc nhở trước 2 ngày                     |
|                                                             |
| +---------------------------------------------------------+ |
| |                 [ KÍCH HOẠT QUY TẮC ĐỊNH KỲ ]           | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

## 4. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be/recurring-transactions`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Lấy danh sách quy tắc định kỳ | `GET` | `/api/v1/recurring-transactions` | `RecurringTransactionQueryDto` (`page`, `limit`, `isPaused`) | `PaginatedResponse<RecurringTransactionResponseDto>` |
| Tạo mới quy tắc định kỳ | `POST` | `/api/v1/recurring-transactions` | `CreateRecurringTransactionDto` (`name`, `amount`, `type`, `frequency`, `startDate`, `accountId`, `categoryId`) | `RecurringTransactionResponseDto` (201 Created) |
| Kích hoạt thực thi ngay lập tức | `POST` | `/api/v1/recurring-transactions/:id/execute-now` | `id` (UUID) | `TransactionResponseDto` (Tạo GD thật và cập nhật số dư) |
| Tạm dừng / Bật lại quy tắc | `PATCH` | `/api/v1/recurring-transactions/:id/toggle-pause` | `id` (UUID) | `{ isPaused: boolean }` |
| Xem chi tiết & Lịch sử chạy | `GET` | `/api/v1/recurring-transactions/:id` | `id` (UUID) | `RecurringTransactionDetailResponseDto` |
| Xóa quy tắc định kỳ | `DELETE`| `/api/v1/recurring-transactions/:id` | `id` (UUID) | Status `200 OK` |
