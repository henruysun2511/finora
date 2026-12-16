# 🚀 KẾ HOẠCH TRIỂN KHAI MODULE CHIA TIỀN GIAO DỊCH (SPLIT-EXPENSES)

- **Mã Module**: `FINORA-MODULE-1.3: Split Expense`
- **Thư mục mã nguồn**: `src/modules/split-expenses`
- **Độ ưu tiên**: 🟠 **HIGH** (Tính năng tương tác nhóm & mạng xã hội quan trọng)
- **Tài liệu phân tích nghiệp vụ**: [split_expense_business_analysis.md](file:///f:/Project/FINORA/business%20logic/mo-ta-nghiep-vu/split_expense_business_analysis.md)
- **Trạng thái**: Ready for Implementation

---

## 1. MỤC TIÊU & PHẠM VI DỰ ÁN (SCOPE & OBJECTIVES)

### 1.1. Mục tiêu cốt lõi
1. **Minh bạch & Dân chủ**: Cho phép chủ chi tiêu chia đều hoặc chia tùy biến linh hoạt cho bạn bè, cung cấp cơ chế biểu quyết và đề xuất lại số tiền (`Counter-proposal`) trước khi chốt.
2. **Bảo toàn số dư kế toán**: Giao dịch chi tiêu ban đầu của chủ được **giữ nguyên số tiền thực chi** để khớp 100% với biến động tài khoản ngân hàng. Phần bạn bè nợ sẽ được tự động hạch toán sang công nợ (`LOANS`).
3. **Tự động hóa sổ sách (Automation)**: Khi tất cả bạn bè đồng thuận (100% `ACCEPTED`) và chủ bấm chốt, hệ thống mở Database Transaction tự động sinh các khoản nợ phải thu ([`Loan`](file:///f:/Project/FINORA/finora_be/src/modules/loans/entities/loan.entity.ts)) trong module Vay Nợ.
4. **Thông báo đa kênh (Realtime Alerts)**: Bắn Push Notification khi có lời mời chia, khi có đề xuất lại số tiền, khi phiên được chốt hoặc bị hủy.

---

## 2. KIẾN TRÚC TỔNG THỂ & PHỤ THUỘC LIÊN MODULE (CROSS-MODULE INTEGRATION)

```mermaid
flowchart TD
    subgraph SplitExpensesModule [src/modules/split-expenses]
        Controller[SplitExpensesController] --> Service[SplitExpensesService]
        Service --> SplitRepo[ExpenseSplitRepository]
        Service --> PartRepo[SplitParticipantRepository]
    end

    subgraph ExternalModules [Các Module Phụ Thuộc]
        TransactionsModule[TransactionsModule<br/>Đọc Transaction gốc]
        FriendsModule[FriendsModule<br/>Xác thực bạn bè accepted]
        LoansModule[LoansModule<br/>Tự động tạo bản ghi nợ]
        NotificationsModule[NotificationsModule<br/>Gửi thông báo đẩy]
    end

    Service -.->|1. findEntityById| TransactionsModule
    Service -.->|2. assertAreFriends / getAcceptedFriendIds| FriendsModule
    Service -.->|3. createLoan| LoansModule
    Service -.->|4. createNotification| NotificationsModule
```

### Các Module tích hợp:
- **`TransactionsModule`**: Xác thực giao dịch gốc (phải là `EXPENSE`, thuộc quyền sở hữu của chủ và chưa bị xóa mềm).
- **`FriendsModule`**: Đảm bảo tất cả người tham gia trong danh sách chia đều có quan hệ bạn bè hợp lệ (`status = ACCEPTED`).
- **`LoansModule`**: Khi phiên chuyển sang `CONFIRMED`, tự động gọi `LoansService.createLoan(...)` để tạo bản ghi công nợ loại `LoanType.LENT`.
- **`NotificationsModule`**: Gửi thông báo đến từng cá nhân khi có cập nhật trong phiên chia.

---

## 3. MÔ HÌNH DỮ LIỆU & MIGRATION DATABASE

### 3.1. Các bảng cơ sở dữ liệu
1. **`expense_splits`**:
   - `id`: UUID (PK)
   - `transaction_id`: UUID (FK $\rightarrow$ `transactions`, UNIQUE, `onDelete: CASCADE`)
   - `wallet_id`: UUID (FK $\rightarrow$ `wallets`, `onDelete: CASCADE`)
   - `created_by_id`: UUID (FK $\rightarrow$ `users`, `onDelete: CASCADE`)
   - `total_amount`: Decimal(15,2)
   - `split_type`: Enum `SplitType` (`equal`, `custom`, `percentage`)
   - `status`: Enum `SplitStatus` (`pending`, `all_accepted`, `confirmed`, `cancelled`)
   - `created_at`, `updated_at`, `deleted_at`
2. **`split_participants`**:
   - `id`: UUID (PK)
   - `split_id`: UUID (FK $\rightarrow$ `expense_splits`, `onDelete: CASCADE`)
   - `user_id`: UUID (FK $\rightarrow$ `users`, `onDelete: CASCADE`)
   - Unique constraint: `UNIQUE(split_id, user_id)`
   - `assigned_amount`: Decimal(15,2)
   - `proposed_amount`: Decimal(15,2), nullable
   - `status`: Enum `ParticipantStatus` (`pending`, `accepted`, `rejected`, `proposed`)
   - `note`: Text, nullable
   - `loan_id`: UUID (FK $\rightarrow$ `loans`, nullable, `onDelete: SET NULL`)
   - `is_settled`: Boolean (default `false`)
   - `created_at`, `updated_at`

### 3.2. Migration Script
- Viết file migration TypeORM: `src/infrastructures/database/migrations/<timestamp>-AddExpenseSplitsModule.ts`.
- Tạo 2 bảng, 3 kiểu enum postgres, các chỉ mục (indexes) và các ràng buộc khóa ngoại `CASCADE`.

---

## 4. ĐẶC TẢ RESTFUL APIS

| STT | Method | Đường dẫn Endpoint | Mô tả nghiệp vụ | Quyền hạn |
| :---: | :---: | :--- | :--- | :---: |
| 1 | `POST` | `/api/v1/transactions/:transactionId/splits` | Khởi tạo phiên chia tiền cho một giao dịch chi tiêu | Chủ giao dịch |
| 2 | `GET` | `/api/v1/transactions/:transactionId/splits` | Lấy chi tiết phiên chia gắn với giao dịch | Thành viên trong phiên |
| 3 | `GET` | `/api/v1/splits/my-splits` | Lấy danh sách các phiên chia mà người dùng làm chủ hoặc tham gia | Đăng nhập |
| 4 | `GET` | `/api/v1/splits/:splitId` | Xem chi tiết 1 phiên chia theo `splitId` | Thành viên trong phiên |
| 5 | `PATCH` | `/api/v1/splits/:splitId/respond` | Bạn bè phản hồi: Đồng ý, Từ chối hoặc Đề xuất lại số tiền | Người tham gia |
| 6 | `PUT` | `/api/v1/splits/:splitId/rebalance` | Chủ điều chỉnh lại số tiền phân bổ cho các bạn bè | Chủ phiên chia |
| 7 | `POST` | `/api/v1/splits/:splitId/confirm` | Chủ xác nhận chốt phiên $\rightarrow$ Tự động sinh `Loan` công nợ | Chủ phiên chia |
| 8 | `DELETE`| `/api/v1/splits/:splitId` | Chủ hủy bỏ phiên chia tiền | Chủ phiên chia |

---

## 5. THIẾT KẾ CHI TIẾT CÁC TẦNG MÃ NGUỒN (LAYERED DESIGN)

```text
src/modules/split-expenses/
├── dto/
│   ├── request/
│   │   ├── create-split.dto.ts               # Payload khởi tạo phiên chia
│   │   ├── split-participant-item.dto.ts     # Dữ liệu từng người trong create/rebalance
│   │   ├── respond-split.dto.ts              # Action: accept, reject, propose (amount, note)
│   │   ├── rebalance-split.dto.ts            # Payload điều chỉnh lại mức chia
│   │   └── split-query.dto.ts                # Bộ lọc danh sách (status, role: owner/participant)
│   └── response/
│       ├── split-response.dto.ts             # Thông tin phiên chia & tiến độ
│       ├── split-participant-response.dto.ts # Thông tin người tham gia & trạng thái
│       └── my-splits-summary-response.dto.ts # Thống kê số tiền bạn bè nợ tôi / tôi nợ bạn bè
├── entities/
│   ├── expense-split.entity.ts               # (Đã di dời vào)
│   └── split-participant.entity.ts           # (Đã di dời vào)
├── enums/
│   ├── split-type.enum.ts                    # (Đã di dời vào)
│   ├── split-status.enum.ts                  # (Đã di dời vào)
│   └── participant-status.enum.ts            # (Đã di dời vào)
├── exceptions/
│   └── split-expense.exception.ts            # Danh mục Exception chuyên biệt
├── mapper/
│   └── split-expense.mapper.ts               # Map Entity <-> DTO
├── repositories/
│   ├── expense-split.repository.ts           # Truy vấn TypeORM bảng expense_splits
│   └── split-participant.repository.ts       # Truy vấn TypeORM bảng split_participants
├── split-expenses.controller.ts              # Routing & Swagger documentation
├── split-expenses.service.ts                 # Business logic, thuật toán làm tròn & ACID
└── split-expenses.module.ts                  # Khai báo NestJS Module
```

---

## 6. CÁC QUY TẮC NGHIỆP VỤ & THUẬT TOÁN ĐẶC BIỆT

### 6.1. Thuật toán Làm tròn Tiền lẻ khi Chia đều (`EQUAL`)
Khi tổng tiền không chia hết cho số người tham gia (ví dụ $100.000$ chia $3$):
$$\text{baseAmount} = \lfloor \text{totalAmount} / n \rfloor = 33.333$$
$$\text{remainder} = \text{totalAmount} - (\text{baseAmount} \times n) = 1$$
- Người $1 \dots (n-1)$ nhận `baseAmount` ($33.333$).
- Người cuối cùng nhận: $\text{baseAmount} + \text{remainder} = 33.334$.
- Đảm bảo: $\sum \text{assignedAmount} \equiv \text{totalAmount}$ (sai số 0 đồng).

### 6.2. Kiểm tra Đồng thuận Tuyệt đối (100% Consensus)
- Trước khi chốt phiên (`confirm`), hệ thống kiểm tra:
  ```typescript
  const allAccepted = split.participants.every(
    (p) => p.status === ParticipantStatus.ACCEPTED,
  );
  if (!allAccepted) {
    throw new SplitConsensusNotReachedException();
  }
  ```
- Nếu còn bất kỳ người nào ở trạng thái `PENDING`, `REJECTED`, hoặc `PROPOSED`, việc chốt phiên sẽ bị chặn và trả về mã lỗi cụ thể (400 Bad Request).

### 6.3. Database Transaction ACID khi Chốt phiên (`confirm`)
Thực hiện trong cùng 1 Database Transaction:
1. Lock bản ghi `ExpenseSplit` (`pessimistic_write`).
2. Cập nhật `split.status = SplitStatus.CONFIRMED`.
3. Duyệt từng `SplitParticipant`:
   - Nếu `p.userId !== split.createdById` (người khác, không phải chủ):
     - Gọi `LoansService.createLoan` tạo bản ghi nợ loại `LENT` cho chủ.
     - Gán `p.loanId = loan.id`.
   - Lưu lại `SplitParticipant`.
4. Gửi thông báo đến tất cả bạn bè: *"Giao dịch chia tiền <tên hóa đơn> đã được chốt. Khoản nợ đã được ghi vào sổ nợ."*

---

## 7. KẾ HOẠCH HÀNH ĐỘNG THEO TỪNG GIAI ĐOẠN (ROADMAP & CHECKLIST)

### 🔹 Giai đoạn 1: Khởi tạo Cơ sở hạ tầng Module (Foundations)
- [ ] **Task 1.1**: Tạo file `split-expenses.module.ts`, đăng ký vào `app.module.ts`.
- [ ] **Task 1.2**: Viết migration TypeORM tạo 2 bảng `expense_splits` và `split_participants` trên Neon DB.
- [ ] **Task 1.3**: Xây dựng hệ thống Exception chuyên biệt:
  - `SplitExpenseNotFoundException` (404)
  - `SplitAlreadyExistsException` (409 - Giao dịch đã có phiên chia)
  - `SplitConsensusNotReachedException` (400 - Chưa đủ 100% đồng thuận)
  - `InvalidSplitTotalAmountException` (400 - Tổng tiền chia không khớp với hóa đơn)
  - `NotSplitParticipantException` (403 - Không thuộc phiên chia)
  - `SplitAlreadyConfirmedException` (400 - Phiên đã chốt không thể sửa)

### 🔹 Giai đoạn 2: Tầng Data Access & Mapping (Repositories & DTOs)
- [ ] **Task 2.1**: Tạo các Request DTOs: `CreateSplitDto`, `SplitParticipantItemDto`, `RespondSplitDto`, `RebalanceSplitDto`, `SplitQueryDto`.
- [ ] **Task 2.2**: Tạo các Response DTOs: `SplitResponseDto`, `SplitParticipantResponseDto`.
- [ ] **Task 2.3**: Xây dựng `ExpenseSplitRepository` và `SplitParticipantRepository` với các query tối ưu (eager loading quan hệ `user`, `split`, `loan`).
- [ ] **Task 2.4**: Xây dựng `SplitExpenseMapper` để chuyển đổi Entity sang DTO.

### 🔹 Giai đoạn 3: Nghiệp vụ Lõi (Service & Business Engine)
- [ ] **Task 3.1**: Triển khai `createSplit`: Kiểm tra giao dịch gốc, xác thực quan hệ bạn bè, phân bổ số tiền theo kiểu (EQUAL, CUSTOM), làm tròn tiền lẻ, lưu DB và bắn thông báo.
- [ ] **Task 3.2**: Triển khai `respondSplit`: Xử lý phản hồi của bạn bè (Đồng ý / Từ chối / Đề xuất lại số tiền và ghi chú). Tự động cập nhật trạng thái phiên sang `ALL_ACCEPTED` nếu đủ 100%.
- [ ] **Task 3.3**: Triển khai `rebalanceSplit`: Cho phép chủ điều chỉnh lại số tiền sau khi thương lượng với bạn bè.
- [ ] **Task 3.4**: Triển khai `confirmSplit`: Mở DB Transaction, kiểm tra 100% accepted, đổi trạng thái sang `CONFIRMED`, gọi `LoansService` tự động sinh các khoản nợ tương ứng.
- [ ] **Task 3.5**: Triển khai `cancelSplit`: Hủy phiên chia và thông báo cho bạn bè.
- [ ] **Task 3.6**: Triển khai `getMySplits`: Lấy danh sách các phiên chia kèm thống kê tổng tiền phải thu / phải trả.

### 🔹 Giai đoạn 4: Tầng Controller & API Documentation
- [ ] **Task 4.1**: Xây dựng `SplitExpensesController` với đầy đủ Swagger Decorators, ApiResponse, Guards (`JwtAuthGuard`, `PermissionsGuard`).
- [ ] **Task 4.2**: Bổ sung quyền phân quyền: `SPLIT_EXPENSES_CREATE`, `SPLIT_EXPENSES_READ`, `SPLIT_EXPENSES_UPDATE`, `SPLIT_EXPENSES_DELETE` vào `permission.constant.ts`.

### 🔹 Giai đoạn 5: Bộ Kiểm thử Tự động (Automated Testing Suite)
- [ ] **Task 5.1**: Unit Test thuật toán phân bổ tiền lẻ (Equal Split Rounding Rule).
- [ ] **Task 5.2**: Unit Test quy trình đồng thuận: Bạn bè đề xuất lại $\rightarrow$ Chủ duyệt $\rightarrow$ 100% Accepted.
- [ ] **Task 5.3**: Integration Test luồng chốt phiên (`confirmSplit`) $\rightarrow$ Xác nhận sinh đúng bản ghi trong bảng `loans`.
- [ ] **Task 5.4**: Chạy `npm run build` và kiểm thử toàn diện Jest.

---

## 8. TIÊU CHÍ HOÀN THÀNH (DEFINITION OF DONE - DOD)

1. Mọi API trong bảng đặc tả đều hoạt động đúng thiết kế, có đầy đủ Swagger Docs.
2. Tổng số tiền chia luôn khớp chính xác 100% với số tiền của giao dịch gốc (không lệch 1 đồng do làm tròn).
3. Không bao giờ được phép chốt phiên nếu còn người chưa đồng thuận (`Consensus Rule`).
4. Khi chốt phiên, các khoản nợ trong `LOANS` được sinh ra tự động và liên kết chính xác với người tham gia (`loanId`).
5. Giao dịch gốc giữ nguyên số tiền, số dư tài khoản của chủ không bị biến động sai lệch.
6. Bộ Unit & Integration Test đạt tỷ lệ Passed 100%, không phát sinh lỗi biên dịch TypeScript.
