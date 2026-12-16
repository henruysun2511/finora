# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE GIAO DỊCH ĐỊNH KỲ (RECURRING TRANSACTIONS)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò
Module **Giao dịch định kỳ (Recurring Transactions)** là bộ máy tự động hóa việc ghi chép các nghĩa vụ tài chính và nguồn thu có tính chất lặp đi lặp lại theo chu kỳ:
1. **Giải phóng công sức nhập liệu thủ công**:
   - Người dùng chỉ cần thiết lập quy tắc một lần cho các khoản thu/chi cố định: Tiền thuê nhà, hóa đơn điện nước/internet, học phí, phí gửi xe, gói thuê bao (Netflix, Spotify, iCloud), lãi trả góp hàng tháng, hoặc tiền lương định kỳ.
2. **Tự động sinh giao dịch thực tế & Cập nhật số dư**:
   - Đến đúng ngày đến hạn (`nextRunDate`), hệ thống ngầm (NestJS Cron Scheduler) sẽ tự động tạo một bản ghi `Transaction` hợp lệ và cập nhật số dư tài khoản tương ứng, đảm bảo số dư trong app luôn khớp chuẩn xác với tài khoản ngân hàng thực tế.
3. **Cảnh báo tức thì**:
   - Bắn thông báo Realtime `NotificationType.RECURRING_EXECUTED` ngay sau khi giao dịch tự động được tạo thành công để người dùng luôn nắm bắt được dòng tiền của mình.

---

### 1.2. Phân loại Chu kỳ Lặp (`RecurrencePeriod`)

Hệ thống hỗ trợ 6 loại tần suất lặp:
* `DAILY`: Hàng ngày (ví dụ: tiền ăn trưa, tiền cà phê cố định).
* `WEEKLY`: Hàng tuần (ví dụ: tiền chợ cuối tuần).
* `BIWEEKLY`: 2 tuần một lần (chu kỳ trả lương kiểu phương Tây hoặc đóng hụi).
* `MONTHLY`: Hàng tháng (chu kỳ phổ biến nhất: tiền nhà, internet, lương).
* `QUARTERLY`: Hàng quý / 3 tháng một lần (tiền học phí, bảo hiểm định kỳ).
* `YEARLY`: Hàng năm (tiền bảo hiểm xe, tên miền, học phí năm).

---

### 1.3. Thuật toán Tính toán Kỳ Thực Thi Tiếp Theo (`nextRunDate`)

Sau khi thực thi tạo giao dịch thành công cho kỳ hiện tại, hệ thống tự động tính ngày thực thi kế tiếp theo quy tắc:
$$\text{nextRunDate}_{\text{mới}} = \text{nextRunDate}_{\text{hiện tại}} + \text{frequency}$$

> [!WARNING]
> **Xử lý ngày cuối tháng (End-of-Month Edge Cases)**:
> Nếu ngày thiết lập ban đầu là ngày 31 hàng tháng:
> - Tháng 1: 31/01
> - Tháng 2: Tự động lùi về ngày cuối cùng của tháng 2 (28/02 hoặc 29/02 nếu năm nhuận).
> - Tháng 4: Tự động lùi về 30/04.
> - Tháng 5: Trở lại đúng ngày 31/05.

---

### 1.4. Vòng đời Trạng thái & Cơ chế Dừng Tự Động
* `is_paused = false`: Lịch định kỳ đang hoạt động bình thường, sẽ được Cron quét và thực thi.
* `is_paused = true`: Lịch định kỳ đang bị tạm dừng (do người dùng chủ động bấm Tạm dừng, hoặc đã hoàn thành hết hạn).
* **Cơ chế Dừng Tự Động**: Nếu thiết lập có ngày kết thúc (`endDate`), sau khi thực thi nếu phát hiện $\text{nextRunDate}_{\text{mới}} > \text{endDate} \rightarrow$ Hệ thống tự động chuyển `is_paused = true` (Đã hoàn thành toàn bộ chu kỳ lặp).

---

## 2. DANH SÁCH CHỨC NĂNG (FEATURE LIST)

### ⚙️ Nhóm 1: Quản lý Quy tắc Lặp (Recurring Rules Management)
* **Tạo quy tắc định kỳ mới**: Thiết lập tên, số tiền, loại thu/chi, tài khoản trích tiền, danh mục, chu kỳ lặp, ngày bắt đầu và ngày kết thúc (tùy chọn).
* **Chỉnh sửa quy tắc**: Sửa số tiền, đổi tài khoản nguồn, đổi danh mục hoặc ngày hết hạn.
* **Tạm dừng (`Pause`) & Tiếp tục (`Resume`)**: Tạm ngưng thực thi khi tạm thời chưa phát sinh chi phí (ví dụ nghỉ hè không cần đóng tiền trọ).
* **Xóa quy tắc**: Xóa mềm quy tắc (các giao dịch lịch sử đã sinh ra trong quá khứ vẫn được giữ nguyên vẹn).

### 🤖 Nhóm 2: Tự động Hóa Chạy Ngầm (Cron Job Scheduler)
* **Quét tự động hàng ngày**: Cron Job chạy vào 00:00:00 mỗi đêm (hoặc định kỳ mỗi giờ) để tìm các quy tắc đến hạn.
* **Thực thi giao dịch an toàn (ACID & Lock)**: Tạo `Transaction` có gắn `recurringTransactionId` và điều chỉnh số dư tài khoản theo cơ chế Pessimistic Lock.
* **Thực thi thủ công tức thì (`Execute Now`)**: Cho phép người dùng bấm nút *"Thực hiện ngay hôm nay"* mà không cần chờ đến giờ quét của Cron Job.

### 📊 Nhóm 3: Theo dõi Dòng tiền Dự phóng (Forecast & History)
* **Danh sách giao dịch con đã sinh ra**: Xem toàn bộ lịch sử các giao dịch đã từng được tạo tự động bởi quy tắc này.
* **Dự báo chi phí cố định tháng tới**: Thống kê tổng số tiền chi phí cố định phải trả trong tháng tới dựa trên các lịch định kỳ đang `ACTIVE`.

---

## 3. DANH SÁCH TỔNG QUÁT 7 APIS

```
[Màn hình Danh sách Giao dịch định kỳ] ──► 1. GET    /api/v1/recurring-transactions (Lọc, phân trang)
  ├── Nút "Tạo lịch định kỳ mới" ───────► 2. POST   /api/v1/recurring-transactions
  └── Nút "Thực hiện ngay hôm nay" ──────► 3. POST   /api/v1/recurring-transactions/:id/execute-now
                                               │
[Màn hình Chi tiết Quy tắc định kỳ] ────► 4. GET    /api/v1/recurring-transactions/:id (Kèm lịch sử giao dịch)
  ├── Nút "Chỉnh sửa" ───────────────────► 5. PUT    /api/v1/recurring-transactions/:id
  ├── Nút "Tạm dừng" / "Tiếp tục" ──────► 6. PATCH  /api/v1/recurring-transactions/:id/toggle-pause
  └── Nút "Xóa quy tắc" ─────────────────► 7. DELETE /api/v1/recurring-transactions/:id
```

---

## 4. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `GET /api/v1/recurring-transactions` — Danh sách lịch định kỳ

* **Mô tả nghiệp vụ**: Lấy danh sách các giao dịch định kỳ của người dùng trong một ví cụ thể. Hỗ trợ lọc theo trạng thái (đang chạy / tạm dừng) và loại thu/chi.
* **Ngữ cảnh sử dụng trên UI**: Màn hình **"Chi tiêu định kỳ / Thuê bao"**.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification (`RecurringTransactionQueryDto`)
* `walletId` (UUID, không bắt buộc - mặc định ví cá nhân).
* `type` (Enum: `EXPENSE`, `INCOME`, không bắt buộc).
* `isPaused` (Boolean, không bắt buộc): Lọc theo trạng thái chạy/tạm dừng.
* `page` (Number, mặc định 1), `limit` (Number, mặc định 20).

#### Output Specification (HTTP 200 OK)
```json
{
  "items": [
    {
      "id": "rec-1234-uuid",
      "name": "Tiền thuê căn hộ Vinhomes",
      "type": "EXPENSE",
      "amount": 7500000,
      "currency": "VND",
      "frequency": "MONTHLY",
      "accountName": "Vietcombank",
      "category": {
        "id": "cat-house-uuid",
        "name": "Nhà cửa & Thuê nhà",
        "icon": "home"
      },
      "nextRunDate": "2026-11-01T00:00:00.000Z",
      "endDate": "2027-10-01T00:00:00.000Z",
      "isPaused": false,
      "createdAt": "2026-10-01T00:00:00.000Z"
    }
  ],
  "pagination": {
    "total": 1,
    "page": 1,
    "limit": 20,
    "totalPages": 1
  }
}
```

---

### API 2: `POST /api/v1/recurring-transactions` — Tạo quy tắc định kỳ mới

* **Mô tả nghiệp vụ**: Thiết lập một lịch giao dịch tự động mới.
* **Ngữ cảnh sử dụng trên UI**: Nút **"+"** trên màn hình Giao dịch định kỳ.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Người dùng phải có quyền ghi trên ví và tài khoản thanh toán.

#### Input Specification (`CreateRecurringTransactionDto`)
```json
{
  "walletId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "accountId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "categoryId": "c2d3e4f5-a6b7-8c9d-0e1f-2a3b4c5d6e7f",
  "name": "Gói Netflix 4K",
  "type": "EXPENSE",
  "amount": 260000,
  "currency": "VND",
  "frequency": "MONTHLY",
  "startDate": "2026-10-25T00:00:00.000Z",
  "endDate": null,
  "executeImmediately": false
}
```

#### Ràng buộc Validation
* `amount > 0`.
* `startDate`: Bắt buộc, ngày bắt đầu hiệu lực.
* `endDate`: Tùy chọn. Nếu có, phải lớn hơn `startDate`.
* `executeImmediately`: Boolean (mặc định `false`). Nếu `true`, hệ thống sẽ tạo ngay 1 giao dịch hôm nay và đặt `nextRunDate` vào kỳ kế tiếp.

#### Logic xử lý Step-by-Step
1. Kiểm tra quyền của `userId` đối với `walletId`, `accountId` và `categoryId`.
2. Xác định `nextRunDate`:
   - Nếu `executeImmediately = false`: `nextRunDate = startDate`.
   - Nếu `executeImmediately = true`: Tạo ngay 1 giao dịch hôm nay, `nextRunDate` được tính cộng thêm 1 chu kỳ.
3. Lưu bản ghi vào bảng `recurring_transactions`.
4. Trả về `RecurringTransactionResponseDto` (HTTP 201 Created).

---

### API 3: `POST /api/v1/recurring-transactions/:id/execute-now` — Thực thi ngay hôm nay

* **Mô tả nghiệp vụ**: Cho phép người dùng chủ động kích hoạt tạo giao dịch ngay lập tức mà không cần chờ đến lịch quét nửa đêm của Cron Job.
* **Ngữ cảnh sử dụng trên UI**: Nút bấm **"Thanh toán / Ghi nhận ngay"** bên cạnh mỗi khoản định kỳ.
* **Logic xử lý Step-by-Step (Trong 1 DB Transaction ACID)**:
  1. Tìm bản ghi theo `id` kèm kiểm tra quyền sở hữu.
  2. Khóa ghi tài khoản `accountId` (`SELECT FOR UPDATE`).
  3. Gọi `TransactionsService.createTransaction`:
     - `recurringTransactionId: rec.id`.
     - `amount: rec.amount`, `type: rec.type`, `accountId: rec.accountId`, `categoryId: rec.categoryId`.
     - `note: '[Định kỳ] ' + rec.name`.
  4. Tính toán `nextRunDate` mới cộng thêm 1 chu kỳ `frequency`.
  5. Nếu `endDate` có giá trị và `nextRunDate > endDate` $\rightarrow$ Gán `isPaused = true`.
  6. Lưu cập nhật `recurring_transactions`.
  7. Bắn thông báo `NotificationType.RECURRING_EXECUTED`.
  8. Trả về thông tin giao dịch vừa tạo thành công (HTTP 200 OK).

---

### API 4: `GET /api/v1/recurring-transactions/:id` — Chi tiết quy tắc & Lịch sử con

* **Mô tả nghiệp vụ**: Xem toàn diện thông tin quy tắc định kỳ kèm danh sách các giao dịch con đã từng được sinh ra trong quá khứ (`transactions WHERE recurring_transaction_id = :id`).
* **Output Specification (HTTP 200 OK)**:
```json
{
  "id": "rec-1234-uuid",
  "name": "Gói Netflix 4K",
  "amount": 260000,
  "frequency": "MONTHLY",
  "nextRunDate": "2026-11-25T00:00:00.000Z",
  "isPaused": false,
  "totalExecutedTimes": 5,
  "totalAmountSpent": 1300000,
  "executionHistory": [
    {
      "transactionId": "tx-001",
      "amount": 260000,
      "date": "2026-10-25T00:00:00.000Z"
    },
    {
      "transactionId": "tx-000",
      "amount": 260000,
      "date": "2026-09-25T00:00:00.000Z"
    }
  ]
}
```

---

### API 5: `PUT /api/v1/recurring-transactions/:id` — Sửa quy tắc định kỳ

* **Mô tả nghiệp vụ**: Cập nhật số tiền, tài khoản nguồn, chu kỳ lặp hoặc ngày kết thúc.
* **Lưu ý**: Các giao dịch cũ đã tạo trong quá khứ không bị ảnh hưởng, chỉ áp dụng cho các lần chạy tiếp theo.

---

### API 6: `PATCH /api/v1/recurring-transactions/:id/toggle-pause` — Tạm dừng / Tiếp tục

* **Mô tả nghiệp vụ**: Bật/tắt trạng thái tạm ngưng thực thi của lịch định kỳ.
* **Logic xử lý**:
  - Đảo ngược cờ: `rec.isPaused = !rec.isPaused`.
  - Nếu kích hoạt lại (`isPaused` chuyển từ `true` sang `false`) và `nextRunDate < CURRENT_DATE` $\rightarrow$ Tự động điều chỉnh `nextRunDate` về ngày đến hạn hợp lệ gần nhất trong tương lai.
  - Lưu và trả về `{ "isPaused": rec.isPaused }`.

---

### API 7: `DELETE /api/v1/recurring-transactions/:id` — Xóa quy tắc định kỳ

* **Mô tả nghiệp vụ**: Xóa bỏ quy tắc định kỳ.
* **Ràng buộc an toàn dữ liệu**:
  - Khóa ngoại trên bảng `transactions`: `recurring_transaction_id` có cấu hình **`ON DELETE SET NULL`**.
  - Khi xóa quy tắc định kỳ, các giao dịch cũ đã phát sinh trong quá khứ **KHÔNG BỊ XÓA**, chỉ chuyển trường liên kết `recurringTransactionId` về `null` để bảo toàn lịch sử sổ sách tài chính.

---

## 5. THIẾT KẾ BỘ MÁY CHẠY NGẦM CRON JOB (NESTJS SCHEDULE)

### 5.1. Cấu hình Cron Job Worker
* Sử dụng package `@nestjs/schedule`.
* Đăng ký cron job chạy mỗi ngày vào lúc 00:00:00 giờ hệ thống:
  ```typescript
  @Cron(CronExpression.EVERY_DAY_AT_MIDNIGHT)
  async handleRecurringTransactionsCron() {
    this.logger.log('Bắt đầu quét các giao dịch định kỳ đến hạn...');
    await this.recurringService.processDueRecurringTransactions();
  }
  ```

### 5.2. Quy trình Xử lý Batch (Batch Processing Step-by-Step)
1. **Truy vấn danh sách đến hạn**:
   ```sql
   SELECT * FROM recurring_transactions
   WHERE is_paused = false
     AND next_run_date <= CURRENT_TIMESTAMP
     AND deleted_at IS NULL
   ORDER BY next_run_date ASC;
   ```
2. **Xử lý từng giao dịch (Tuần tự với Transaction riêng biệt)**:
   - Dùng vòng lặp `for...of` (không dùng `Promise.all` đồng loạt để tránh khóa nghẽn DB).
   - Mỗi item chạy trong 1 `try...catch` độc lập:
     - Mở Transaction.
     - Khóa tài khoản và kiểm tra số dư. Nếu tài khoản không đủ tiền $\rightarrow$ Ghi log lỗi, bắn thông báo cảnh báo cho người dùng, **không làm dừng tiến trình của các người dùng khác**.
     - Tạo `Transaction` thực tế.
     - Tính `nextRunDate` mới, lưu lại.
     - Bắn realtime notification `NotificationType.RECURRING_EXECUTED`.
     - Commit Transaction.

---

## 6. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `RecurringTransactionNotFoundException` | 404 | *"Không tìm thấy quy tắc giao dịch định kỳ"* | `id` không tồn tại hoặc đã bị xóa |
| `InvalidRecurrenceDateException` | 400 | *"Ngày kết thúc phải lớn hơn ngày bắt đầu"* | `endDate <= startDate` |
| `AccountInsufficientBalanceException` | 400 | *"Tài khoản không đủ số dư để thực thi giao dịch định kỳ"* | Số dư ví < số tiền định kỳ |
| `RecurringRuleAlreadyPausedException` | 400 | *"Lịch định kỳ này đang ở trạng thái tạm dừng"* | Bấm thực thi khi đã quá hạn kết thúc |

---

---

## 7. CẤU TRÚC THƯ MỤC MODULE (DIRECTORY STRUCTURE)

Cấu trúc thư mục được thiết kế chuẩn mực theo Clean Architecture và cấu trúc đồng bộ của các module khác trong FINORA:

```
src/modules/recurring-transactions/
├── dto/
│   ├── request/
│   │   ├── create-recurring-transaction.dto.ts      # Payload tạo lịch định kỳ mới
│   │   ├── update-recurring-transaction.dto.ts      # Payload cập nhật lịch định kỳ
│   │   └── recurring-transaction-query.dto.ts       # Bộ lọc phân trang & trạng thái
│   └── response/
│       ├── recurring-transaction-response.dto.ts     # DTO danh sách tinh gọn
│       └── recurring-transaction-detail-response.dto.ts # DTO chi tiết kèm lịch sử con
├── entities/
│   └── recurring-transaction.entity.ts              # Entity ánh xạ bảng recurring_transactions
├── enums/
│   └── recurrence-period.enum.ts                    # Enum DAILY, WEEKLY, MONTHLY... (hoặc common)
├── exceptions/
│   └── recurring-transaction.exception.ts           # Domain exceptions của module
├── mapper/
│   └── recurring-transaction.mapper.ts              # Ánh xạ giữa Entity và DTO
├── repositories/
│   └── recurring-transaction.repository.ts          # Truy vấn DB & quét các giao dịch đến hạn
├── schedulers/
│   └── recurring-transactions.scheduler.ts          # @Cron Job chạy ngầm định kỳ 00:00:00
├── utils/
│   └── recurrence-date-calculator.util.ts           # Hàm tính nextRunDate & xử lý ngày cuối tháng
├── recurring-transactions.controller.ts             # 7 REST Endpoints với Swagger
├── recurring-transactions.service.ts                # Nghiệp vụ cốt lõi, batch processing & lock
└── recurring-transactions.module.ts                 # Khai báo Module, Scheduler & Provider

test/recurring-transactions/
├── recurring-transactions.controller.spec.ts        # Unit test Controller
├── recurring-transactions.service.spec.ts           # Unit test Service & Batch processing
├── recurring-transactions.scheduler.spec.ts         # Unit test Cron job trigger
└── recurrence-date-calculator.spec.ts               # Unit test thuật toán tính ngày cuối tháng
```

---

## 8. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### 📋 Giai đoạn 1: Chuẩn hóa Schema & Entities
- [ ] Cập nhật ánh xạ cột trong [recurring-transaction.entity.ts](file:///f:/Project/FINORA/finora_be/src/modules/recurring-transactions/entities/recurring-transaction.entity.ts) khớp 100% với bảng `recurring_transactions` trong DB (`wallet_id`, `name`, `currency`, `start_date`, `end_date`, `is_paused`).
- [ ] Tạo các exceptions: `recurring-transaction.exception.ts`.
- [ ] Tạo DTOs:
  - Request: `create-recurring-transaction.dto.ts`, `update-recurring-transaction.dto.ts`, `recurring-query.dto.ts`.
  - Response: `recurring-transaction-response.dto.ts`, `recurring-detail-response.dto.ts`.

### 📋 Giai đoạn 2: Repositories & Thuật toán Ngày tháng
- [ ] Tạo `RecurringTransactionRepository`:
  - `findDueTransactions(currentDate)`: Quét các bản ghi đến hạn.
  - `findPaged(walletId, query)`: Tìm kiếm phân trang.
- [ ] Viết hàm tiện ích tính ngày `calculateNextRunDate(currentDate, frequency)` xử lý hoàn hảo ngày cuối tháng.

### 📋 Giai đoạn 3: Nghiệp vụ Service & Cron Job Scheduler
- [ ] Cài đặt `@nestjs/schedule` (nếu chưa có).
- [ ] Triển khai `RecurringTransactionsScheduler`: Định nghĩa `@Cron` quét hàng ngày lúc nửa đêm.
- [ ] Triển khai `RecurringTransactionsService`:
  - `createRule`, `updateRule`, `deleteRule`, `togglePause`.
  - `executeNow(id)`: Thực thi thủ công.
  - `processDueRecurringTransactions()`: Xử lý batch tự động cho scheduler.
  - Tích hợp `NotificationsService` bắn thông báo `RECURRING_EXECUTED`.

### 📋 Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `RecurringTransactionsController` với 7 endpoints đầy đủ Swagger.
- [ ] Đăng ký `ScheduleModule.forRoot()` và `RecurringTransactionsModule` vào `AppModule`.
- [ ] Viết bộ Unit Test kiểm tra chính xác thuật toán cộng ngày chu kỳ và xử lý batch.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
