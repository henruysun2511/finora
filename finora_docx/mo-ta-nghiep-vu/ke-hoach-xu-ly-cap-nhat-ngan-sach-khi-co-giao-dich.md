# 📋 ĐẶC TẢ TASK: XỬ LÝ CẬP NHẬT NGÂN SÁCH KHI PHÁT SINH GIAO DỊCH

- **Mã Task**: `TASK-BUDGET-SYNC-01`
- **Module liên quan**: `TransactionsModule` (Giao dịch) $\longleftrightarrow$ `BudgetsModule` (Ngân sách) $\longleftrightarrow$ `NotificationsModule` (Thông báo)
- **Độ ưu tiên**: 🔴 **CRITICAL** (Tính năng cốt lõi đảm bảo kỷ luật tài chính và toàn vẹn dữ liệu)
- **Trạng thái**: Ready for Implementation / Review

---

## 1. BỐI CẢNH & MỤC TIÊU (CONTEXT & OBJECTIVES)

### 1.1. Bối cảnh
Khi người dùng quản lý tài chính cá nhân hoặc đội nhóm, họ thường thiết lập các hạn mức ngân sách (ví dụ: *Ăn uống 5.000.000 VND / tháng*). 
Mỗi khi có một khoản chi tiêu diễn ra (dù là thêm thủ công, quét hóa đơn, giao dịch định kỳ hay đồng bộ ngân hàng), hệ thống phải **tự động trừ số tiền khả dụng** và **theo dõi sát sao tiến độ chi tiêu**.

### 1.2. Mục tiêu kỹ thuật
1. **Toàn vẹn dữ liệu (Data Consistency - ACID)**:
   - Việc ghi nhận giao dịch và cập nhật số tiền đã chi (`spentAmount`) của ngân sách phải nằm trong **cùng một Database Transaction**. Nếu một trong hai bước gặp lỗi, toàn bộ thao tác phải được Rollback.
2. **Xử lý toàn diện mọi kịch bản phát sinh**:
   - Thêm mới giao dịch (`createTransaction`).
   - Sửa giao dịch (`updateTransaction`): Đổi số tiền, đổi danh mục, đổi ngày giao dịch sang kỳ khác, đổi ví/tài khoản.
   - Xóa giao dịch (`deleteTransaction`): Hoàn lại số tiền chi tiêu.
   - Giao dịch trong quá khứ (Backdated transactions): Lan truyền cập nhật Rollover sang các kỳ tiếp theo.
3. **Phòng chống Race Condition (Đồng thời nhiều giao dịch)**:
   - Áp dụng cơ chế khóa phù hợp (Pessimistic Write Lock) trên bản ghi `budget_periods` để chống hiện tượng mất cập nhật (Lost Update) khi có nhiều giao dịch chi tiêu được tạo cùng lúc.
4. **Hệ thống cảnh báo thông minh & Non-blocking**:
   - Kích hoạt cảnh báo khi đạt mốc **80%** và **100%**.
   - Bắn thông báo ngoài Database Transaction để tránh block kết nối cơ sở dữ liệu.
   - Chống spam: Mỗi kỳ chỉ gửi cảnh báo từng mốc 1 lần duy nhất, chỉ kích hoạt lại khi số tiền tụt xuống dưới ngưỡng và vượt trở lại.

---

## 2. MA TRẬN KỊCH BẢN TÁC ĐỘNG (TRIGGER MATRIX)

| STT | Hành động giao dịch | Tác động dữ liệu giao dịch | Xử lý cập nhật Ngân sách (`BudgetsService`) |
| :---: | :--- | :--- | :--- |
| **1** | **Tạo giao dịch `EXPENSE`** | Thêm mới bản ghi chi tiêu | • Tìm các `Budget` đang hoạt động khớp `(walletId, categoryId)`.<br>• Xác định hoặc tự sinh kỳ `BudgetPeriod` chứa ngày giao dịch.<br>• `spentAmount += amount`.<br>• Kiểm tra ngưỡng 80% / 100% ➔ Tạo `BudgetAlertEvent`.<br>• Lan truyền tính lại Rollover cho các kỳ tương lai (nếu bật `isRolloverEnabled`). |
| **2** | **Tạo giao dịch `INCOME` hoặc `TRANSFER`** | Thêm thu nhập hoặc chuyển khoản | • **Bỏ qua**, ngân sách chỉ theo dõi các khoản chi tiêu (`EXPENSE`). |
| **3** | **Xóa giao dịch** (Soft Delete) | Ẩn giao dịch chi tiêu | • `spentAmount = Math.max(0, spentAmount - amount)`.<br>• Nếu % chi tiêu tụt xuống $< 80\%$, reset cờ cảnh báo (`warningAlertSent = false`, `exceededAlertSent = false`).<br>• Lan truyền tính lại Rollover các kỳ sau. |
| **4** | **Sửa: Đổi số tiền** (`amount`) | Số tiền mới $\neq$ cũ | • `spentAmount += (newAmount - oldAmount)`.<br>• Kiểm tra lại ngưỡng cảnh báo và lan truyền Rollover. |
| **5** | **Sửa: Đổi ngày** (`transactionDate`) | Ngày giao dịch chuyển sang kỳ khác (ví dụ từ tháng 9 sang tháng 10) | • **Kỳ cũ**: `spentAmount -= oldAmount`, tính lại Rollover kỳ cũ.<br>• **Kỳ mới**: `spentAmount += newAmount`, tính lại Rollover kỳ mới.<br>• Đánh giá lại cờ cảnh báo trên cả hai kỳ. |
| **6** | **Sửa: Đổi Danh mục** (`categoryId`) | Chuyển từ Danh mục A sang B | • **Ngân sách danh mục A**: Giảm trừ `spentAmount -= oldAmount`.<br>• **Ngân sách danh mục B**: Cộng thêm `spentAmount += newAmount`. |
| **7** | **Sửa: Đổi Ví / Tài khoản** | Chuyển sang Tài khoản thuộc Ví khác | • Hủy tác động trên ngân sách của Ví cũ.<br>• Ghi nhận tác động lên ngân sách tương ứng của Ví mới. |
| **8** | **Giao dịch quá khứ** (Backdated) | `transactionDate < currentPeriod` | • Cập nhật `spentAmount` của kỳ quá khứ.<br>• **Cascade Rollover**: Tự động tính toán lại số dư chuyển tiếp cho các kỳ tiếp theo đến hiện tại. |

---

## 3. THIẾT KẾ KIẾN TRÚC & LUỒNG XỬ LÝ (ARCHITECTURE & DATA FLOW)

### 3.1. Sơ đồ tuần tự (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Client as Người dùng / Mobile App
    participant TS as TransactionsService
    participant BS as BudgetsService
    participant DB as Neon PostgreSQL (TypeORM)
    participant NS as NotificationsService

    Client->>TS: Yêu cầu Tạo / Sửa / Xóa Giao dịch
    Note over TS,DB: 1. Bắt đầu Database Transaction (ACID)
    TS->>DB: 2. Cập nhật số dư Account & Lưu Transaction
    TS->>BS: 3. syncTransactionChange(previous, next, manager)
    
    alt Không phải EXPENSE
        BS-->>TS: Bỏ qua, trả về alerts = []
    else Là EXPENSE
        BS->>DB: 4. Tìm các Budget active theo (walletId, categoryId)
        loop Từng Budget khớp
            BS->>DB: 5. ensurePeriodThrough (Pessimistic Lock BudgetPeriod)
            BS->>BS: 6. Tính toán spentAmount mới = max(0, spent + delta)
            BS->>BS: 7. Kiểm tra ngưỡng 80% & 100%
            alt Vượt ngưỡng cảnh báo mới
                BS->>BS: Bật cờ warningAlertSent / exceededAlertSent & gom Event
            else Tụt dưới 80% do sửa/xóa
                BS->>BS: Reset cờ warningAlertSent = false, exceededAlertSent = false
            end
            BS->>DB: 8. Lưu BudgetPeriod
            alt isRolloverEnabled = true
                BS->>DB: 9. refreshFollowingRollovers (Lan truyền Rollover sang các kỳ sau)
            end
        end
        BS-->>TS: Trả về danh sách alerts
    end
    
    Note over TS,DB: 10. Commit Database Transaction
    
    alt Có phát sinh alerts
        TS->>BS: 11. notifyBudgetAlerts(alerts) (Non-blocking)
        BS->>NS: 12. Gửi thông báo đến toàn bộ thành viên trong Ví
    end
    TS-->>Client: 13. Trả về kết quả giao dịch thành công
```

### 3.2. Cấu trúc Dữ liệu Đầu vào & Đầu ra của Bộ đồng bộ (`syncTransactionChange`)

```typescript
export interface TransactionBudgetImpact {
  walletId: string;
  categoryId: string;
  amount: number;
  type: TransactionType;
  transactionDate: Date;
}

export interface BudgetAlertEvent {
  budgetId: string;
  walletId: string;
  categoryName: string;
  percentage: number;
  type: NotificationType.BUDGET_WARNING | NotificationType.BUDGET_EXCEEDED;
}
```

---

## 4. CHI TIẾT NGHIỆP VỤ NÂNG CAO

### 4.1. Cơ chế Lan truyền Rollover khi sửa đổi trong quá khứ (Cascade Rollover Propagation)
Khi người dùng nhập bù giao dịch ngày 10/08 trong khi hiện tại là tháng 10:
$$\text{Tháng 8} \xrightarrow{\text{spentAmount} \uparrow} \text{remaining} \downarrow \xrightarrow{\text{rollover} \downarrow} \text{Tháng 9} \xrightarrow{\text{effectiveLimit} \downarrow} \text{Tháng 10}$$
- Thuật toán `refreshFollowingRollovers`:
  1. Lấy tất cả các kỳ sau kỳ hiện tại theo thứ tự tăng dần thời gian (`startDate ASC`).
  2. Với mỗi kỳ $i$, tính:
     $$\text{rolloverAmount}_i = \text{effectiveLimit}_{i-1} - \text{spentAmount}_{i-1}$$
  3. Cập nhật `rolloverAmount` của kỳ $i$ và lưu vào cơ sở dữ liệu.
  4. Lặp tiếp tục cho đến kỳ mới nhất.

### 4.2. Chống Race Condition (Khóa đồng thời)
- Khi hai giao dịch chi tiêu diễn ra gần như cùng lúc trên cùng một danh mục (ví dụ người dùng thao tác nhanh hoặc batch sync):
  ```sql
  SELECT * FROM budget_periods 
  WHERE budget_id = :budgetId AND start_date = :startDate 
  FOR UPDATE;
  ```
- Việc sử dụng `pessimistic_write` lock đảm bảo giao dịch thứ hai phải chờ giao dịch thứ nhất hoàn tất tính toán `spentAmount`, tránh việc ghi đè số tiền dẫn đến sai lệch ngân sách.

### 4.3. Chống Spam Thông báo (Alert Throttling)
- Sử dụng hai cờ boolean trong bảng `budget_periods`:
  - `warning_alert_sent` (mốc 80%)
  - `exceeded_alert_sent` (mốc 100%)
- **Quy tắc kích hoạt**:
  - Chỉ gửi thông báo khi tỷ lệ chạm hoặc vượt mốc **VÀ** cờ tương ứng đang là `false` **VÀ** ngày hiện tại nằm trong kỳ (`isTodayInPeriod`).
  - Nếu chi tiêu tiếp tục tăng (ví dụ từ 85% lên 90%), cờ `warning_alert_sent` đã là `true` nên sẽ **không** bắn thêm thông báo.
  - Khi vượt 100%, cờ `exceeded_alert_sent` được bật và gửi thông báo vượt ngân sách.
  - Nếu có thao tác xóa bớt giao dịch làm chi tiêu giảm xuống dưới 80%, cả hai cờ tự động reset về `false`.

---

## 5. DANH SÁCH CÁC CÔNG VIỆC CẦN THỰC HIỆN (TASK BREAKDOWN)

### Giai đoạn 1: Chuẩn hóa & Khóa đồng thời (Backend Hardening)
- [x] **Task 1.1**: Bổ sung `setLock('pessimistic_write')` vào `BudgetPeriodRepository.findByDate`, `createOrGet` và `findAfter` khi chạy cùng `EntityManager`.
- [x] **Task 1.2**: Kiểm tra và hỗ trợ quy đổi tỷ giá tiền tệ (Multi-currency conversion qua `ExchangeRatesService`) khi `transaction.currency !== wallet.defaultCurrency`.
- [x] **Task 1.3**: Rà soát điều kiện dừng và hiệu năng của `refreshFollowingRollovers` khi chuỗi kỳ kéo dài.

### Giai đoạn 2: Tối ưu Thông báo & Trải nghiệm
- [x] **Task 2.1**: Tinh chỉnh nội dung thông báo (`title`, `body`) chứa rõ: Tên ví, Tên danh mục, Tỷ lệ đã tiêu, Số tiền còn lại thực tế `(spentAmount / effectiveLimit)`.
- [x] **Task 2.2**: Đảm bảo `notifyBudgetAlerts` được gọi ngoài Database Transaction để không làm nghẽn kết nối database.

### Giai đoạn 3: Bộ Test tự động (Automated Test Suite)
- [x] **Task 3.1**: Unit Test `syncTransactionChange` cho các trường hợp: Tạo mới chi tiêu, Sửa tăng/giảm tiền, Xóa chi tiêu.
- [x] **Task 3.2**: Unit Test kịch bản quy đổi đa tiền tệ (Multi-currency).
- [x] **Task 3.3**: Unit Test kịch bản đổi danh mục chi tiêu (Category change swap spending).
- [x] **Task 3.4**: Unit Test kịch bản xóa giao dịch reset cờ cảnh báo (Alert reset dưới 80%).
- [x] **Task 3.5**: 48/48 test suites passed 100%.

---

## 6. TIÊU CHÍ HOÀN THÀNH (DEFINITION OF DONE - DOD)

1. Mọi thao tác Thêm / Sửa / Xóa giao dịch `EXPENSE` đều cập nhật chính xác `spentAmount` của ngân sách liên quan.
2. Giao dịch `INCOME` và `TRANSFER` tuyệt đối không làm biến động ngân sách chi tiêu.
3. Cảnh báo 80% và 100% được gửi đúng thời điểm, không bị lặp lại/spam.
4. Xóa giao dịch hoặc giảm tiền giao dịch khiến % chi tiêu tụt xuống $< 80\%$ sẽ tự động khôi phục khả năng cảnh báo cho các lần chi tiêu tiếp theo.
5. Kiểm thử Unit & Integration Tests đạt tỷ lệ thành công 100%, không phát sinh lỗi biên dịch TypeScript.
