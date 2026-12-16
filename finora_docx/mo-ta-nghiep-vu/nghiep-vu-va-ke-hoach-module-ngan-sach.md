# TÀI LIỆU NGHIỆP VỤ & KẾ HOẠCH TRIỂN KHAI MODULE NGÂN SÁCH (BUDGET MANAGEMENT)

---

## 1. TỔNG QUAN NGHIỆP VỤ (BUSINESS OVERVIEW)

### 1.1. Mục tiêu & Giá trị cốt lõi
Module **Ngân sách (Budgets)** là "trung tâm kiểm soát kỷ luật tài chính" của FINORA, giúp người dùng:
1. **Thiết lập hạn mức chi tiêu**: Định trước số tiền tối đa được phép chi cho từng nhóm nhu cầu (Ăn uống, Mua sắm, Di chuyển...) trong một khung thời gian nhất định (Tuần / Tháng / Năm).
2. **Theo dõi tiến độ chi tiêu thời gian thực (Realtime Tracking)**: Luôn nắm rõ đã chi bao nhiêu, còn lại bao nhiêu, và mỗi ngày còn lại trong kỳ được phép tiêu tối đa bao nhiêu tiền để không "cháy túi".
3. **Cảnh báo chủ động qua Socket.IO**: Tự động phát hiện nguy cơ vượt ngân sách và gửi thông báo cảnh báo tức thì (`BUDGET_ALERT`) khi chạm mốc 80%, 100% hoặc bội chi.
4. **Cơ chế cộng dồn chu kỳ (Rollover)**: Thưởng cho người tiết kiệm (tiền thừa tháng trước cộng dồn vào hạn mức tháng sau) hoặc phạt bội chi (tháng trước tiêu lố thì tháng sau bị trừ bớt hạn mức).

---

## 2. QUY TẮC NGHIỆP VỤ CHI TIẾT (BUSINESS RULES)

### 2.1. Ràng buộc & Phạm vi Ngân sách
- **Loại danh mục**: Ngân sách **CHỈ áp dụng cho Danh mục Chi tiêu (`EXPENSE`)**, không áp dụng cho Thu nhập (`INCOME`).
- **Phạm vi quản lý**: Ngân sách gắn liền với một Ví (`wallet_id`). Thành viên có quyền `OWNER` hoặc `ADMIN`/`MEMBER` (write access) trong ví mới được phép tạo/sửa/xóa ngân sách.
- **Ràng buộc duy nhất (Unique Constraint)**:
  - Trong cùng một ví, mỗi danh mục và chu kỳ chỉ tồn tại **DUY NHẤT 1 ngân sách hoạt động**:
    $$\text{Unique}(\text{wallet\_id}, \text{category\_id}, \text{period})$$
  - Tránh xung đột hoặc chồng chéo hạn mức cho cùng một mục đích chi tiêu.

### 2.2. Chu kỳ Ngân sách (`period`)
Hỗ trợ 3 loại chu kỳ từ enum `RecurrencePeriod`:
1. **`WEEKLY` (Tuần)**: Bắt đầu từ Thứ Hai (00:00:00) đến Chủ Nhật (23:59:59).
2. **`MONTHLY` (Tháng)**: Bắt đầu từ ngày đầu tháng đến ngày cuối cùng của tháng (mặc định phổ biến nhất).
3. **`YEARLY` (Năm)**: Bắt đầu từ ngày 01/01 đến hết ngày 31/12 của năm đó.

### 2.3. Cơ chế Quản lý Chu kỳ & Bảng `budget_periods`
Mỗi khi một ngân sách được kích hoạt trong một khoảng thời gian, hệ thống duy trì một bản ghi chu kỳ tương ứng (`budget_periods`) lưu lại:
- `limit_amount`: Hạn mức gốc được cấu hình.
- `spent_amount`: Tổng số tiền thực tế đã chi tiêu trong khoảng thời gian đó.
- `rollover_amount`: Số tiền dư (dương) hoặc bội chi (âm) chuyển sang từ chu kỳ liền trước.
- **Hạn mức khả dụng thực tế (Effective Limit)**:
  $$\text{Effective Limit} = \text{limit\_amount} + \text{rollover\_amount}$$
- **Số tiền còn lại (Remaining Amount)**:
  $$\text{Remaining} = \text{Effective Limit} - \text{spent\_amount}$$
- **Tỷ lệ chi tiêu (Spending Percentage)**:
  $$\text{Percentage} = \left(\frac{\text{spent\_amount}}{\text{Effective Limit}}\right) \times 100\%$$

### 2.4. Quy tắc Cộng dồn Ngân sách (`is_rollover = true`)
Khi kết thúc chu kỳ (ví dụ sang tháng mới):
- **Nếu chu kỳ trước còn dư tiền** ($\text{spent} < \text{limit}$):
  $$\text{rollover} = \text{Effective Limit} - \text{spent\_amount} > 0$$
  $\rightarrow$ Chu kỳ mới được tăng thêm khoản tiền tiết kiệm được.
- **Nếu chu kỳ trước bội chi** ($\text{spent} > \text{limit}$):
  $$\text{rollover} = \text{Effective Limit} - \text{spent\_amount} < 0$$
  $\rightarrow$ Chu kỳ mới bị giảm bớt hạn mức tương ứng để bù lại.
- **Nếu `is_rollover = false`**: Mọi chu kỳ mới đều reset `rollover_amount = 0`.

---

## 3. LUỒNG TÍCH HỢP LIÊN MODULE (CROSS-MODULE INTEGRATION)

### 3.1. Tích hợp với `TransactionsModule` (Tự động cập nhật ngân sách)

```
[Người dùng tạo / sửa / xóa giao dịch EXPENSE]
                     │
                     ▼
             TransactionsService
                     │
         (1) Cập nhật số dư tài khoản
                     │
         (2) Gọi BudgetsService.applyTransactionImpact()
                     │
                     ├─► Tìm ngân sách khớp `walletId` & `categoryId` trong chu kỳ hiện tại
                     │   (Nếu không có ngân sách nào thiết lập cho category này -> Bỏ qua)
                     │
                     ├─► Cập nhật `spent_amount` trên bản ghi `budget_periods`
                     │
                     └─► Kiểm tra ngưỡng cảnh báo (Threshold Checks):
                              │
                              ├─► Đạt >= 80%  --> Bắn NotificationsService.createNotification(BUDGET_ALERT)
                              ├─► Đạt >= 100% --> Bắn NotificationsService.createNotification(BUDGET_ALERT)
                              └─► Bội chi     --> Bắn NotificationsService.createNotification(BUDGET_ALERT)
```

### 3.2. Chống spam thông báo cảnh báo (Alert Throttling)
- Tránh việc mỗi khi phát sinh thêm 1 giao dịch nhỏ sau mốc 80% lại bắn thông báo liên tục:
  - Hệ thống chỉ bắn cảnh báo mức **80% đúng 1 lần duy nhất** trong chu kỳ đó.
  - Khi vượt mốc **100%**, bắn cảnh báo mức 100% **đúng 1 lần**.
  - Nếu sửa/xóa giao dịch khiến chi tiêu giảm xuống dưới 80%, cờ cảnh báo được reset để có thể cảnh báo lại nếu chi tiêu tăng trở lại.

---

## 4. ĐẶC TẢ REST APIS (API SPECIFICATION)

### 4.1. Danh sách Endpoints

| STT | Phương thức | Đường dẫn API | Mô tả nghiệp vụ | Quyền hạn |
| :---: | :---: | :--- | :--- | :---: |
| 1 | `POST` | `/api/v1/budgets` | Tạo mới một ngân sách cho danh mục | `MEMBER` (write) |
| 2 | `GET` | `/api/v1/budgets` | Lấy danh sách ngân sách của các ví (kèm tiến độ chi tiêu hiện tại) | `MEMBER` (read) |
| 3 | `GET` | `/api/v1/budgets/:id` | Xem chi tiết 1 ngân sách kèm lịch sử các chu kỳ (`periods`) | `MEMBER` (read) |
| 4 | `PUT` | `/api/v1/budgets/:id` | Cập nhật hạn mức, chu kỳ, hoặc cờ rollover | `MEMBER` (write) |
| 5 | `DELETE` | `/api/v1/budgets/:id` | Xóa ngân sách | `MEMBER` (write) |
| 6 | `GET` | `/api/v1/budgets/:id/status` | Lấy tiến độ chi tiêu thời gian thực & gợi ý chi tiêu mỗi ngày | `MEMBER` (read) |
| 7 | `POST` | `/api/v1/budgets/:id/reset-period` | Chủ động chuyển chu kỳ mới (kèm rollover nếu có) | `MEMBER` (write) |

---

### 4.2. Chi tiết Payload & Response mẫu

#### A. Tạo Ngân sách (`POST /api/v1/budgets`)
**Request Body**:
```json
{
  "walletId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "categoryId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "period": "MONTHLY",
  "limitAmount": 5000000,
  "startDate": "2026-10-01",
  "isRollover": true
}
```

#### B. Xem Tiến độ Ngân sách (`GET /api/v1/budgets/:id/status`)
**Response Body**:
```json
{
  "statusCode": 200,
  "message": "Lấy tiến độ ngân sách thành công",
  "data": {
    "budgetId": "b1c2d3e4-uuid-budget",
    "category": {
      "id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
      "name": "Ăn uống",
      "icon": "utensils",
      "color": "#FF5722"
    },
    "period": "MONTHLY",
    "startDate": "2026-10-01",
    "endDate": "2026-10-31",
    "daysRemaining": 13,
    "limitAmount": 5000000.00,
    "rolloverAmount": 200000.00,
    "effectiveLimit": 5200000.00,
    "spentAmount": 3900000.00,
    "remainingAmount": 1300000.00,
    "percentage": 75.00,
    "dailyBudgetRemaining": 100000.00,
    "alertStatus": "SAFE"
  }
}
```
> Trong đó `alertStatus` gồm 3 mức:
> - `SAFE`: Tiêu dưới 80% hạn mức.
> - `WARNING`: Tiêu từ 80% đến dưới 100%.
> - `EXCEEDED`: Tiêu vượt quá 100% (bội chi).

---

## 5. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (IMPLEMENTATION PLAN)

### Giai đoạn 1: Chuẩn bị Cấu trúc Module & DTOs
- [x] Entity đã có sẵn: [budget.entity.ts](file:///f:/Project/FINORA/finora_be/src/modules/budgets/entities/budget.entity.ts) và [budget-period.entity.ts](file:///f:/Project/FINORA/finora_be/src/modules/budgets/entities/budget-period.entity.ts).
- [ ] Tạo DTOs trong `src/modules/budgets/dto/`:
  - Request: `create-budget.dto.ts`, `update-budget.dto.ts`, `budget-query.dto.ts`.
  - Response: `budget-response.dto.ts`, `budget-status-response.dto.ts`.
- [ ] Tạo Mapper: `src/modules/budgets/mapper/budget.mapper.ts`.
- [ ] Tạo Exceptions: `src/modules/budgets/exceptions/budget.exception.ts` (ví dụ: `BudgetDuplicateException`, `BudgetNotFoundException`, `InvalidCategoryTypeException`).

### Giai đoạn 2: Tầng Dữ liệu (Repositories)
- [ ] Tạo `src/modules/budgets/repositories/budget.repository.ts`:
  - `save`, `findById`, `findByWalletAndCategory`, `findActiveBudgetsByWallet`.
- [ ] Tạo `src/modules/budgets/repositories/budget-period.repository.ts`:
  - `findCurrentPeriod(budgetId, date)`, `findLatestPeriod(budgetId)`, `createPeriod`.

### Giai đoạn 3: Nghiệp vụ cốt lõi (BudgetsService)
- [ ] Kiểm tra quyền trên Ví (`WalletsService.assertWalletAccess`).
- [ ] Kiểm tra danh mục phải thuộc loại `EXPENSE` (`CategoriesService`).
- [ ] Tự động khởi tạo bản ghi `budget_periods` đầu tiên tương ứng khi tạo ngân sách.
- [ ] Tính toán công thức `effectiveLimit`, `remainingAmount`, `percentage`, `dailyBudgetRemaining`.
- [ ] Phương thức `syncTransactionToBudget(walletId, categoryId, amountDelta, transactionDate)`: Được gọi từ `TransactionsService` khi thêm/sửa/xóa giao dịch.

### Giai đoạn 4: Tích hợp Cảnh báo Realtime (WebSocket Notification)
- [ ] Khi chi tiêu chạm 80% hoặc 100%:
  - Gọi `NotificationsService.createNotification()` với `type = NotificationType.BUDGET_ALERT`.
  - Socket.IO tự động đẩy pop-up thông báo tức thì đến điện thoại và máy tính của các thành viên trong ví.

### Giai đoạn 5: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `src/modules/budgets/budgets.controller.ts` với đầy đủ Swagger Docs.
- [ ] Đăng ký `BudgetsModule` vào `AppModule`.
- [ ] Viết bộ Unit Tests toàn diện cho Controller, Service, Repository.
- [ ] Đảm bảo 100% tests PASS và đẩy lên Git.
