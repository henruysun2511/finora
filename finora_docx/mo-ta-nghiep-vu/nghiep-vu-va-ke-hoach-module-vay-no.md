# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE VAY / NỢ (LOANS & DEBTS)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò
Module **Quản lý Vay / Nợ (Loans & Debts)** là một **Sổ ghi nợ cá nhân thông minh**:
* **Sổ ghi độc lập**: Mỗi người tự quản lý sổ nợ của mình. Khi User A ghi nợ B, hệ thống chỉ điều chỉnh số dư ví của A, **không tự động ép tạo nợ hay trừ/cộng tiền vào tài khoản User B** (chống ghi khống làm sai lệch tài chính của người khác).
* **Đối tượng linh hoạt**:
  - Người ngoài đời / Ngân hàng: Nhập tên tự do (`contactName`: *"Anh Nam đồng nghiệp"*, *"Ngân hàng VPBank"*, *"Chị Lan chủ nhà"*).
  - Bạn bè trên FINORA: Có thể liên kết (`counterpartyUserId`) để hỗ trợ tính năng **Nhắc nợ 1-click** và gửi thông báo Realtime.
* **3 Loại khoản vay (`LoanType`)**:
  - `LENT`: Cho vay (Chủ nợ $\rightarrow$ Chờ thu tiền về).
  - `BORROWED`: Đi vay (Con nợ $\rightarrow$ Có nghĩa vụ trả tiền).
  - `INSTALLMENT`: Mua hàng trả góp (Nợ tài sản trả dần theo kỳ).

---

### 1.2. Vòng đời Trạng thái Khoản Vay (`LoanStatus`)
- `ACTIVE`: Khoản nợ đang có hiệu lực và còn số dư nợ ($0 < \text{remainingAmount} \le \text{principalAmount}$).
- `SETTLED`: Khoản nợ đã được tất toán toàn bộ ($\text{remainingAmount} = 0$).
- `OVERDUE`: Đã quá ngày đến hạn (`dueDate < CURRENT_DATE`) mà vẫn chưa trả xong ($\text{remainingAmount} > 0$).

```
                      [Tạo khoản vay/nợ mới]
                                │
                                ▼
                         ┌────────────┐
                         │   ACTIVE   │
                         └──────┬─────┘
                  ┌─────────────┴─────────────┐
                  │ Thanh toán đủ 100%        │ Quá ngày dueDate mà còn nợ
                  ▼                           ▼
           ┌─────────────┐             ┌─────────────┐
           │   SETTLED   │◄────────────┤   OVERDUE   │
           └─────────────┘  Thanh toán └─────────────┘
                              nốt nợ
```

---

### 1.3. Cơ chế Kế toán Ghi nhận Kép (Dual-Record Mechanism)
Khi người dùng thực hiện **Trả nợ / Thu nợ** với `affectsBalance = true`:
1. **Bản ghi 1 (`loan_payments`)**: Quản lý tiến độ món nợ, giảm trừ số nợ còn lại (`remainingAmount`). Khi trả hết $100\%$ ($remainingAmount = 0$) $\rightarrow$ Tự động chuyển `status = 'SETTLED'`.
2. **Bản ghi 2 (`transactions`)**: Tự động sinh 1 bản ghi `Transaction` vào danh mục hệ thống: **"Trả nợ"** (`EXPENSE`) hoặc **"Thu hồi nợ"** (`INCOME`), giúp biến động tiền xuất hiện ngay trên **Lịch sử giao dịch hàng ngày (Daily Grid)**.
3. **An toàn Concurrency**: Mọi thao tác thay đổi số dư và trừ nợ đều thực thi trong **1 ACID Transaction kèm Pessimistic Write Lock (`SELECT FOR UPDATE`)**.

---

### 1.4. Nguyên tắc Bảo mật Tài khoản Bạn bè & Luồng Thông báo (Counterparty Security Flow)

> [!CAUTION]
> **Ranh giới Bảo mật Tài sản Tuyệt đối**:
> Khi User A tạo khoản nợ và liên kết bạn bè (`counterpartyUserId = B`), hệ thống **CHỈ ĐƯỢC PHÉP ĐIỀU CHỈNH SỐ DƯ TÀI KHOẢN CỦA A**.
> **Tuyệt đối KHÔNG tự động trừ tiền hay cộng tiền vào tài khoản của B**, nhằm triệt tiêu nguy cơ bị người khác "ghi khống" làm sai lệch tiền trong ví của mình.

#### Luồng tương tác giữa A và B:
1. **Khi A tạo khoản nợ tag B**:
   - Ví A tự động cộng/trừ tiền theo giao dịch của A.
   - Ví B **không bị biến động số dư**.
   - B nhận được một **Realtime Notification**:
     - Tiêu đề: *"Thông báo khoản vay/nợ mới từ A"*.
     - Nội dung: *"A vừa ghi nhận một khoản [cho bạn vay / vay bạn] số tiền X₫"*.
     - `metadata`: Chứa `loanId`, `amount`, `contactName`, `dueDate`.
2. **Hành động của B trên App**:
   - **Tùy chọn 1 (Lưu vào sổ nợ của tôi)**: Khi B bấm vào thông báo, giao diện mở form Tạo khoản nợ mới với các trường được điền sẵn (đảo chiều: A vay thì B điền là cho vay). **Chính B tự tay chọn tài khoản thanh toán của B và bấm Lưu** $\rightarrow$ Lúc này ví của B mới được cập nhật số dư.
   - **Tùy chọn 2 (Gỡ liên kết nếu bị tag nhầm)**: Nếu B thấy A ghi sai hoặc tag nhầm người, B có nút **"Gỡ liên kết tôi khỏi khoản nợ này"** $\rightarrow$ Hệ thống đặt `counterpartyUserId = null` trên bản ghi của A, khoản nợ của A trở thành nợ ghi chép cá nhân thông thường.

---

## 2. DANH SÁCH TỔNG QUÁT CÁC APIS

```
[Màn hình Danh sách Vay/Nợ] ─────────► 1. GET  /api/v1/loans (Lọc, tìm kiếm, phân trang)
  ├── Widget Thống kê Đầu trang ─────► 2. GET  /api/v1/loans/summary (Tổng nợ cần thu, tổng nợ cần trả)
  └── Nút "Tạo khoản Vay/Nợ mới" ────► 3. POST /api/v1/loans
                                           │
[Màn hình Chi tiết Khoản Vay] ───────► 4. GET  /api/v1/loans/:id
  ├── Nút "Chỉnh sửa" ───────────────► 5. PUT  /api/v1/loans/:id
  ├── Nút "Xóa" ─────────────────────► 6. DELETE /api/v1/loans/:id
  ├── Nút "Nhắc nợ bạn bè" ──────────► 7. POST /api/v1/loans/:id/remind
  ├── Nút "Gỡ tag tôi" (phía bạn bè) ─► 8. DELETE /api/v1/loans/:id/counterparty
  └── Tab "Lịch sử Thanh toán"
        ├── Nút "Trả nợ / Thu nợ" ───► 9. POST /api/v1/loans/:id/payments
        └── Danh sách thanh toán ────► 10. GET  /api/v1/loans/:id/payments
```

---

## 3. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `GET /api/v1/loans` — Lấy danh sách khoản vay/nợ

* **Mô tả nghiệp vụ**: Lấy danh sách các khoản vay, cho vay hoặc trả góp trong một ví cụ thể. Hỗ trợ phân trang, tìm kiếm theo tên đối tác và lọc đa tiêu chí (loại khoản vay, trạng thái nợ).
* **Ngữ cảnh sử dụng trên UI**: Khi người dùng chuyển sang tab **"Sổ nợ / Vay nợ"** trên thanh điều hướng hoặc màn hình quản lý tài chính.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). User phải là thành viên có quyền truy cập vào `walletId` (hoặc mặc định ví cá nhân nếu không truyền).

#### Input Specification
* **Query Parameters (`LoanQueryDto`)**:
  | Tham số | Kiểu | Bắt buộc | Mặc định | Mô tả |
  | :--- | :--- | :---: | :---: | :--- |
  | `walletId` | UUID | Không | Ví cá nhân | UUID của ví cần xem sổ nợ |
  | `type` | Enum | Không | - | `LENT`, `BORROWED`, `INSTALLMENT` |
  | `status` | Enum | Không | - | `ACTIVE`, `SETTLED`, `OVERDUE` |
  | `search` | String | Không | - | Tìm kiếm không dấu theo `contactName` |
  | `page` | Number | Không | `1` | Trang hiện tại (tối thiểu 1) |
  | `limit` | Number | Không | `20` | Số lượng mục trên 1 trang (1 - 100) |

#### Logic xử lý Step-by-Step
1. Xác định `walletId`: Nếu query không có, lấy ví cá nhân mặc định của `userId`.
2. Kiểm tra quyền truy cập của `userId` trên `walletId` qua `WalletsService.getMemberRole`. Nếu không có quyền $\rightarrow$ Ném `WalletAccessDeniedException` (403).
3. Tự động kiểm tra và cập nhật trạng thái `OVERDUE`: Trước khi truy vấn, hệ thống cập nhật các bản ghi có `status = 'ACTIVE'` và `dueDate < CURRENT_DATE` sang `OVERDUE`.
4. Xây dựng Query TypeORM:
   - Điều kiện bắt buộc: `walletId = :walletId` và `deletedAt IS NULL`.
   - Nếu có `type`: Thêm điều kiện `type = :type`.
   - Nếu có `status`: Thêm điều kiện `status = :status`.
   - Nếu có `search`: Thêm điều kiện `contactName ILIKE :search`.
   - Sắp xếp: Ưu tiên `OVERDUE` lên đầu, sau đó `createdAt DESC`.
   - Phân trang: `.skip((page - 1) * limit).take(limit)`.
5. Ánh xạ danh sách entity sang `LoanResponseDto` kèm tính toán tỷ lệ thanh toán:
   $$\text{paidAmount} = \text{principalAmount} - \text{remainingAmount}$$
   $$\text{progressPercentage} = \text{round}\left(\frac{\text{paidAmount}}{\text{principalAmount}} \times 100, 1\right)$$
6. Trả về kết quả phân trang chuẩn `PaginatedResponse.of(items, total, page, limit)`.

#### Output Specification (HTTP 200 OK - Tinh gọn cho List View)
```json
{
  "items": [
    {
      "id": "c1f7a0b3-6c84-4d89-9a6d-e4b52df39001",
      "type": "LENT",
      "contactName": "Anh Nam Đồng Nghiệp",
      "principalAmount": 10000000,
      "remainingAmount": 3000000,
      "progressPercentage": 70.0,
      "currency": "VND",
      "dueDate": "2026-11-01T00:00:00.000Z",
      "status": "ACTIVE"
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

> **Lưu ý tối ưu**: Các trường chi tiết chuyên sâu như `walletId`, `accountId`, `accountName`, `contactInfo`, `counterpartyUserId`, `loanDate`, `note`, `createdAt` được lược bỏ ở màn hình Danh sách và chỉ trả về khi gọi **API 4 (`GET /api/v1/loans/:id`)** để tối ưu hóa tốc độ tải và băng thông mạng.

#### Mã lỗi trả về
* `400 Bad Request`: `walletId` không đúng chuẩn UUID hoặc `limit` vượt quá 100.
* `401 Unauthorized`: Token JWT hết hạn hoặc không hợp lệ.
* `403 Forbidden`: Người dùng không phải thành viên của ví.

---

### API 2: `GET /api/v1/loans/summary` — Thống kê tổng quan sổ nợ

* **Mô tả nghiệp vụ**: Tính toán tổng hợp số tiền cần thu về, số tiền phải trả và số khoản nợ quá hạn để hiển thị Widget thống kê ở đỉnh màn hình.
* **Ngữ cảnh sử dụng trên UI**: Hiển thị 2 thẻ Card lớn trên đầu màn hình: Card xanh *"Cần thu về"* và Card cam *"Cần phải trả"*.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification
* **Query Parameters**:
  - `walletId` (UUID, tùy chọn): Ví cần thống kê. Nếu không truyền, dùng ví cá nhân.

#### Logic xử lý Step-by-Step
1. Kiểm tra quyền truy cập ví của người dùng.
2. Thực thi câu query tổng hợp SQL (Aggregate Query) trên các khoản nợ chưa tất toán (`deletedAt IS NULL AND status IN ('ACTIVE', 'OVERDUE')`):
   - **`totalLent`** (Cần thu về): $\sum \text{remainingAmount}$ với `type = 'LENT'`.
   - **`totalBorrowed`** (Cần phải trả): $\sum \text{remainingAmount}$ với `type IN ('BORROWED', 'INSTALLMENT')`.
   - **`overdueCount`** (Số khoản quá hạn): `COUNT(*)` với `status = 'OVERDUE'`.
   - **`activeCount`** (Số khoản đang hoạt động): `COUNT(*)` với `status = 'ACTIVE'`.
3. Trả về `LoanSummaryResponseDto`.

#### Output Specification (HTTP 200 OK)
```json
{
  "totalLent": 15000000,
  "totalBorrowed": 4500000,
  "netBalance": 10500000,
  "overdueCount": 1,
  "activeCount": 3,
  "currency": "VND"
}
```

---

### API 3: `POST /api/v1/loans` — Tạo khoản vay/nợ mới

* **Mô tả nghiệp vụ**: Ghi nhận một khoản cho vay, đi vay hoặc trả góp mới. Hỗ trợ tự động xuất/nhận tiền vào tài khoản hoặc chỉ ghi sổ nợ (thông qua cờ `affectsBalance`).
* **Ngữ cảnh sử dụng trên UI**: Người dùng bấm nút **"+"** hoặc **"Tạo khoản nợ mới"** trên màn hình Sổ nợ.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification (`CreateLoanDto`)
```json
{
  "walletId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "accountId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "type": "LENT",
  "contactName": "Anh Minh Đồng Nghiệp",
  "contactInfo": "0912345678",
  "counterpartyUserId": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "principalAmount": 5000000,
  "currency": "VND",
  "loanDate": "2026-10-18T10:00:00.000Z",
  "dueDate": "2026-11-18T10:00:00.000Z",
  "affectsBalance": true,
  "note": "Cho vay tiền đóng tiền nhà trọ"
}
```

#### Ràng buộc Validation (Validation Rules)
* `principalAmount > 0` (số dương, tối đa 2 chữ số thập phân).
* `contactName`: Tối thiểu 1 ký tự, tối đa 150 ký tự.
* `type`: Bắt buộc là `LENT`, `BORROWED` hoặc `INSTALLMENT`.
* `dueDate`: Nếu có truyền, phải lớn hơn hoặc bằng `loanDate`.
* `affectsBalance`: Boolean, mặc định `true`.

#### Logic xử lý Step-by-Step (Bắt buộc trong 1 DB Transaction)
1. Kiểm tra quyền ghi (`write`) của người dùng trên `walletId`.
2. Kiểm tra tài khoản `accountId`:
   - Phải tồn tại và thuộc `walletId`.
   - Phải không bị lưu trữ (`isArchived = false`).
3. Khởi tạo Database Transaction ACID:
   - **Bước 3.1 (Khóa ghi tài khoản)**: Thực thi `SELECT ... FOR UPDATE` trên bảng `accounts` cho `accountId`.
   - **Bước 3.2 (Kiểm tra số dư nếu `affectsBalance = true`)**:
     - Nếu `type = 'LENT'`: Trừ tiền người dùng xuất vốn. Nếu `account.balance < principalAmount` $\rightarrow$ Ném `AccountInsufficientBalanceException` (400).
     - Cập nhật số dư:
       - `LENT`: `account.balance -= principalAmount`.
       - `BORROWED`: `account.balance += principalAmount`.
       - `INSTALLMENT`: Không đổi số dư tài khoản tiền mặt (vì đây là mua nợ hàng hóa).
     - Lưu tài khoản đã cập nhật số dư.
   - **Bước 3.3 (Tạo bản ghi Loan)**:
     - Gán: `remainingAmount = principalAmount`.
     - Xác định `status`: Nếu có `dueDate < CURRENT_DATE` thì gán `OVERDUE`, ngược lại gán `ACTIVE`.
     - Lưu vào bảng `loans`.
   - **Bước 3.4 (Tạo bản ghi Transaction đồng bộ)**:
     - Nếu `affectsBalance = true` và `type != 'INSTALLMENT'`:
       - Tự động tạo 1 bản ghi trong bảng `transactions`:
         - `type`: `EXPENSE` (nếu `LENT`), `INCOME` (nếu `BORROWED`).
         - `category`: Gán vào danh mục hệ thống *"Cho vay"* hoặc *"Đi vay"*.
         - `amount`: `principalAmount`.
         - `note`: `Ghi nhận khoản vay: ${contactName}`.
4. **Bắn thông báo (nếu có `counterpartyUserId`)**:
   - Nếu đối tác là bạn bè trên app FINORA $\rightarrow$ Bắn thông báo Socket/Notification `LOAN_DUE` hoặc thông báo ghi nhận nợ cho đối tác.
5. Commit transaction và trả về `LoanResponseDto` (HTTP 201 Created).

#### Mã lỗi trả về
* `400 Bad Request`: `principalAmount <= 0`, hạn trả nhỏ hơn ngày vay, hoặc số dư không đủ.
* `403 Forbidden`: Người dùng không có quyền ghi trên ví.
* `404 Not Found`: Không tìm thấy ví hoặc tài khoản.

---

### API 4: `GET /api/v1/loans/:id` — Chi tiết khoản vay

* **Mô tả nghiệp vụ**: Lấy thông tin toàn diện về khoản nợ: đối tác, hạn trả, lãi suất (nếu có), tiến độ thanh toán và danh sách 5 đợt thanh toán gần nhất.
* **Ngữ cảnh sử dụng trên UI**: Khi người dùng nhấn vào 1 mục trong danh sách sổ nợ để vào màn hình chi tiết.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Người dùng phải có quyền truy cập vào ví chứa khoản nợ này.

#### Logic xử lý Step-by-Step
1. Tìm kiếm khoản nợ theo `id` kèm quan hệ `payments` và `account`.
2. Nếu không tìm thấy hoặc `deletedAt IS NOT NULL` $\rightarrow$ Ném `LoanNotFoundException` (404).
3. Kiểm tra quyền truy cập ví của `userId` đối với `loan.walletId`. Nếu không có quyền $\rightarrow$ Ném `WalletAccessDeniedException` (403).
4. Tính toán số tiền đã trả và % tiến độ.
5. Trả về `LoanDetailResponseDto`.

#### Output Specification (HTTP 200 OK - Chi tiết đầy đủ)
```json
{
  "id": "c1f7a0b3-6c84-4d89-9a6d-e4b52df39001",
  "walletId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "accountId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "accountName": "Vietcombank",
  "type": "LENT",
  "contactName": "Anh Nam Đồng Nghiệp",
  "contactInfo": "0912345678",
  "counterpartyUserId": "b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e",
  "principalAmount": 10000000,
  "remainingAmount": 3000000,
  "paidAmount": 7000000,
  "progressPercentage": 70.0,
  "currency": "VND",
  "loanDate": "2026-10-01T00:00:00.000Z",
  "dueDate": "2026-11-01T00:00:00.000Z",
  "status": "ACTIVE",
  "note": "Cho vay tiền mua xe máy mới",
  "createdAt": "2026-10-01T08:00:00.000Z",
  "updatedAt": "2026-10-18T10:30:00.000Z",
  "recentPayments": [
    {
      "id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
      "amount": 2000000,
      "paymentDate": "2026-10-15T10:00:00.000Z",
      "accountName": "Vietcombank",
      "note": "Trả đợt 2"
    }
  ]
}
```

#### Mã lỗi trả về
* `401 Unauthorized`: Token JWT hết hạn hoặc không hợp lệ.
* `403 Forbidden`: Người dùng không có quyền truy cập ví sở hữu khoản nợ.
* `404 Not Found`: Không tìm thấy khoản nợ (hoặc đã bị xóa mềm).

---

### API 5: `PUT /api/v1/loans/:id` — Cập nhật thông tin khoản vay

* **Mô tả nghiệp vụ**: Cho phép người dùng chỉnh sửa thông tin khoản nợ (gia hạn ngày trả, đổi SĐT đối tác, sửa ghi chú).
* **Ràng buộc quan trọng**:
  - **KHÔNG ĐƯỢC PHÉP SỬA `principalAmount`** nếu khoản nợ đã phát sinh các đợt thanh toán (`payments.length > 0`). Nếu chưa thanh toán, sửa số tiền gốc phải tự động bù trừ lại số dư tài khoản.
  - **KHÔNG ĐƯỢC PHÉP SỬA `type`** (Cho vay không thể chuyển thành Đi vay).

#### Input Specification (`UpdateLoanDto`)
```json
{
  "contactName": "Anh Minh Đồng Nghiệp (Đã đổi SĐT)",
  "contactInfo": "0988776655",
  "dueDate": "2026-12-01T00:00:00.000Z",
  "note": "Minh xin gia hạn trả nợ sang đầu tháng 12"
}
```

#### Logic xử lý Step-by-Step
1. Tìm khoản vay theo `id`, kiểm tra quyền hạn.
2. Kiểm tra nếu khoản nợ đã `SETTLED` $\rightarrow$ Chặn không cho sửa ngày đến hạn.
3. Nếu có cập nhật `dueDate`:
   - Nếu `dueDate >= CURRENT_DATE` và khoản nợ đang `OVERDUE` $\rightarrow$ Tự động chuyển trạng thái trở lại `ACTIVE`.
4. Cập nhật các trường thông tin và lưu vào DB.
5. Trả về `LoanResponseDto` cập nhật.

---

### API 6: `DELETE /api/v1/loans/:id` — Xóa khoản vay

* **Mô tả nghiệp vụ**: Xóa bỏ một khoản nợ nhập nhầm.
* **Ràng buộc an toàn kế toán**:
  - Nếu khoản vay đã phát sinh các đợt thanh toán (`payments.length > 0`): **CHẶN XÓA**, ném lỗi `CannotDeleteLoanWithPaymentsException` (400) để bảo toàn tính toàn vẹn lịch sử giao dịch.
* **Logic xử lý Step-by-Step**:
  1. Kiểm tra tồn tại và quyền hạn trên ví.
  2. Kiểm tra số đợt thanh toán: `COUNT(loan_payments) WHERE loan_id = :id`. Nếu `> 0` $\rightarrow$ Chặn xóa.
  3. Mở Transaction:
     - Nếu khi tạo có trừ/cộng tiền (`affectsBalance = true`) $\rightarrow$ Hoàn tác lại số dư cho tài khoản `accountId`:
       - Nếu là `LENT`: Hoàn lại tiền cho tài khoản (`balance += principalAmount`).
       - Nếu là `BORROWED`: Thu hồi lại tiền (`balance -= principalAmount`).
     - Xóa mềm khoản nợ: `loanRepo.softDelete(id)`.
  4. Trả về thông báo thành công (HTTP 200 OK).

---

### API 7: `POST /api/v1/loans/:id/remind` — Nhắc nợ bạn bè (1-Click Reminder)

* **Mô tả nghiệp vụ**: Chủ nợ nhấn nút **"Nhắc nợ"** để hệ thống tự động bắn một thông báo Realtime qua Socket.IO và Push Notification đến máy người vay.
* **Ngữ cảnh sử dụng trên UI**: Nút bấm hình chiếc chuông *"Nhắc nợ"* trên màn hình chi tiết khoản nợ `LENT`.
* **Điều kiện thực hiện**:
  - Khoản nợ phải là loại `LENT` (Cho vay).
  - Khoản nợ phải có liên kết với tài khoản FINORA của người vay (`counterpartyUserId IS NOT NULL`).
  - Trạng thái khoản nợ phải là `ACTIVE` hoặc `OVERDUE`.

#### Logic xử lý Step-by-Step
1. Kiểm tra khoản nợ:
   - Nếu không có `counterpartyUserId` $\rightarrow$ Ném lỗi `CounterpartyNotAppUserException` (400): *"Khoản nợ này không liên kết với người dùng FINORA nào để gửi thông báo"*.
   - Nếu `status = 'SETTLED'` $\rightarrow$ Ném lỗi `LoanAlreadySettledException` (400): *"Khoản nợ đã được thanh toán hết"*.
2. Chống spam thông báo (Rate Limiting): Kiểm tra nếu vừa gửi nhắc nợ trong vòng 6 tiếng gần nhất $\rightarrow$ Chặn và báo lỗi `ReminderRateLimitException` (429).
3. Gọi [NotificationsService.createNotification](file:///f:/Project/FINORA/finora_be/src/modules/notifications/notifications.service.ts):
   - `userId`: `loan.counterpartyUserId`.
   - `type`: `NotificationType.LOAN_DUE`.
   - `title`: `Nhắc nhở khoản nợ từ ${currentUser.fullName}`.
   - `body`: `Bạn có một khoản nợ ${loan.remainingAmount}₫ đến hạn vào ngày ${loan.dueDate}. Vui lòng kiểm tra và thanh toán.`
   - `relatedEntityType`: `'LOAN'`.
   - `relatedEntityId`: `loan.id`.
4. Trả về kết quả: `{ "success": true, "message": "Đã gửi thông báo nhắc nợ thành công" }`.

---

### API 8: `DELETE /api/v1/loans/:id/counterparty` — Gỡ liên kết bạn bè khỏi khoản nợ

* **Mô tả nghiệp vụ**: Cho phép người được tag (`counterpartyUserId`) tự gỡ bỏ chính mình khỏi một khoản nợ nếu phát hiện người tạo tag nhầm người hoặc ghi khống thông tin.
* **Ngữ cảnh sử dụng trên UI**: Khi người dùng nhận được thông báo *"A vừa ghi nhận khoản nợ với bạn"* $\rightarrow$ Bấm xem chi tiết và chọn nút **"Gỡ tag tôi khỏi khoản nợ này"**.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Người gọi API **phải chính là `counterpartyUserId`** trên khoản nợ đó.

#### Logic xử lý Step-by-Step
1. Tìm khoản nợ theo `id`. Nếu không tồn tại $\rightarrow$ Ném `LoanNotFoundException` (404).
2. Kiểm tra quyền: Nếu `loan.counterpartyUserId !== currentUser.id` $\rightarrow$ Ném lỗi `ForbiddenException` (403): *"Bạn không phải là người được liên kết trong khoản nợ này"*.
3. Cập nhật `loan.counterpartyUserId = null`.
4. Lưu bản ghi vào DB. Khoản nợ phía người tạo vẫn giữ nguyên số tiền và tên chữ `contactName`, nhưng không còn tag tài khoản của người này nữa.
5. Gửi thông báo cho người tạo khoản nợ: `"${currentUser.fullName} đã gỡ liên kết tài khoản khỏi khoản nợ này"`.
6. Trả về `{ "success": true, "message": "Đã gỡ liên kết bạn bè thành công" }` (HTTP 200 OK).

---

### API 9: `POST /api/v1/loans/:id/payments` — Ghi nhận đợt trả nợ / thu hồi nợ (Cốt lõi)

* **Mô tả nghiệp vụ**: Ghi nhận một đợt thanh toán nợ (trả góp định kỳ hoặc trả một phần/toàn bộ số nợ). Áp dụng cơ chế kế toán ghi nhận kép (Dual-Record).
* **Ngữ cảnh sử dụng trên UI**: Người dùng bấm nút **"Trả nợ"** (nếu là con nợ) hoặc **"Thu tiền nợ"** (nếu là chủ nợ).
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification (`CreateLoanPaymentDto`)
```json
{
  "accountId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "amount": 2000000,
  "paymentDate": "2026-10-25T15:00:00.000Z",
  "affectsBalance": true,
  "note": "Minh chuyển khoản trả đợt 1 qua Vietcombank"
}
```

#### Ràng buộc Validation
* `amount > 0` và `amount <= loan.remainingAmount`. Không cho phép trả vượt quá số nợ còn lại.
* `accountId`: Bắt buộc, là tài khoản xuất hoặc nhận tiền.
* `paymentDate`: Không được lớn hơn ngày hiện tại (không ghi chép trước ngày tương lai).

#### Logic xử lý Step-by-Step (Bắt buộc trong 1 DB Transaction ACID)
1. Mở Transaction với mức cô lập chống race condition.
2. **Khóa ghi khoản vay**: `SELECT * FROM loans WHERE id = :id FOR UPDATE`.
   - Nếu `loan.status = 'SETTLED'` hoặc `loan.remainingAmount <= 0` $\rightarrow$ Ném `LoanAlreadySettledException` (400).
   - Nếu `amount > loan.remainingAmount` $\rightarrow$ Ném `PaymentAmountExceedsRemainingException` (400): *"Số tiền thanh toán (${amount}) vượt quá số dư nợ còn lại (${loan.remainingAmount})"*.
3. **Khóa ghi tài khoản thanh toán**: `SELECT * FROM accounts WHERE id = :accountId FOR UPDATE`.
   - Kiểm tra tài khoản không bị lưu trữ.
   - Nếu `affectsBalance = true`:
     - Nếu khoản nợ là `BORROWED` hoặc `INSTALLMENT` (Tôi trả nợ cho người ta $\rightarrow$ Tiền bị trừ):
       - Kiểm tra `account.balance >= amount`. Nếu không đủ $\rightarrow$ Ném `AccountInsufficientBalanceException` (400).
       - Trừ tiền: `account.balance -= amount`.
     - Nếu khoản nợ là `LENT` (Người ta trả nợ cho tôi $\rightarrow$ Tiền được cộng):
       - Cộng tiền: `account.balance += amount`.
     - Lưu tài khoản vào DB.
4. **Cập nhật số nợ còn lại**:
   - `loan.remainingAmount = round2(loan.remainingAmount - amount)`.
   - Nếu `loan.remainingAmount == 0`:
     - Gán `loan.status = 'SETTLED'`.
   - Lưu `loan` vào DB.
5. **Ghi nhận bản ghi thanh toán (`loan_payments`)**:
   - Tạo bản ghi: `loanId`, `accountId`, `amount`, `paymentDate`, `note`.
   - Lưu vào bảng `loan_payments`.
6. **Ghi nhận bản ghi giao dịch đồng bộ (`transactions`)**:
   - Nếu `affectsBalance = true`:
     - Tạo 1 bản ghi trong bảng `transactions`:
       - `walletId`: `loan.walletId`.
       - `accountId`: `dto.accountId`.
       - `type`: `EXPENSE` (nếu trả nợ), `INCOME` (nếu thu nợ).
       - `amount`: `dto.amount`.
       - `category`: Gán danh mục hệ thống *"Trả nợ"* hoặc *"Thu hồi nợ"*.
       - `note`: `dto.note || 'Thanh toán nợ: ' + loan.contactName`.
7. **Bắn thông báo Realtime**:
   - Nếu có `loan.counterpartyUserId` $\rightarrow$ Bắn thông báo `LOAN_PAYMENT_RECEIVED` cho đối tác.
8. Commit Transaction và trả về `LoanPaymentResponseDto`.

#### Output Specification (HTTP 201 Created)
```json
{
  "id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
  "loanId": "c1f7a0b3-6c84-4d89-9a6d-e4b52df39001",
  "accountId": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "accountName": "Vietcombank",
  "amount": 2000000,
  "paymentDate": "2026-10-25T15:00:00.000Z",
  "note": "Minh chuyển khoản trả đợt 1 qua Vietcombank",
  "loanRemainingAmountAfter": 1000000,
  "isLoanSettled": false,
  "createdAt": "2026-10-25T15:00:02.000Z"
}
```

---

### API 10: `GET /api/v1/loans/:id/payments` — Lấy lịch sử thanh toán của khoản nợ

* **Mô tả nghiệp vụ**: Lấy toàn bộ danh sách các đợt trả nợ đã diễn ra của một khoản vay cụ thể, sắp xếp từ mới nhất đến cũ nhất.
* **Ngữ cảnh sử dụng trên UI**: Tab **"Lịch sử thanh toán"** trên màn hình chi tiết khoản nợ.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Người dùng phải có quyền đọc trên ví sở hữu khoản nợ này.

#### Logic xử lý Step-by-Step
1. Kiểm tra khoản nợ `loanId` có tồn tại và thuộc quyền sở hữu của người dùng.
2. Truy vấn bảng `loan_payments` với điều kiện `loanId = :loanId AND deletedAt IS NULL`.
3. Join với bảng `accounts` để lấy `name`, `icon`, `currency` của tài khoản thanh toán.
4. Sắp xếp theo `paymentDate DESC, createdAt DESC`.
5. Trả về danh sách mảng các đối tượng `LoanPaymentResponseDto`.

---

## 4. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `LoanNotFoundException` | 404 | *"Không tìm thấy khoản vay/nợ"* | `id` không tồn tại hoặc đã bị xóa |
| `LoanAlreadySettledException` | 400 | *"Khoản nợ này đã được tất toán toàn bộ"* | Thanh toán hoặc nhắc nợ khi nợ $= 0$ |
| `PaymentAmountExceedsRemainingException` | 400 | *"Số tiền thanh toán vượt quá số dư nợ còn lại"* | Trả nhiều hơn số tiền còn nợ |
| `CannotDeleteLoanWithPaymentsException` | 400 | *"Không thể xóa khoản nợ đã phát sinh lịch sử thanh toán"* | Xóa khoản vay đã có bản ghi payment |
| `CounterpartyNotAppUserException` | 400 | *"Đối tác không liên kết với tài khoản FINORA nào"* | Bấm nhắc nợ cho người ngoài đời |
| `ReminderRateLimitException` | 429 | *"Bạn chỉ có thể gửi nhắc nợ mỗi 6 tiếng một lần"* | Bấm nhắc nợ liên tục gây spam |
| `AccountInsufficientBalanceException` | 400 | *"Số dư tài khoản không đủ để thực hiện thanh toán"* | Tiền trong ví < số tiền cần trả nợ |
| `WalletAccessDeniedException` | 403 | *"Bạn không có quyền truy cập vào ví này"* | Xem/thao tác trên ví của người khác |

---

## 5. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### Giai đoạn 1: Chuẩn hóa Schema & Entities
- [ ] Cập nhật enum `LoanType`: `'LENT'`, `'BORROWED'`, `'INSTALLMENT'` (UPPERCASE).
- [ ] Cập nhật enum `LoanStatus`: `'ACTIVE'`, `'SETTLED'`, `'OVERDUE'` (UPPERCASE).
- [ ] Cập nhật ánh xạ cột trong [loan.entity.ts](file:///f:/Project/FINORA/finora_be/src/modules/loans/entities/loan.entity.ts) và [loan-payment.entity.ts](file:///f:/Project/FINORA/finora_be/src/modules/loans/entities/loan-payment.entity.ts) khớp 100% với bảng `loans` và `loan_payments` trong PostgreSQL Neon.
- [ ] Khai báo toàn bộ DTOs và Exceptions đã đặc tả ở Mục 3 và Mục 4.

### Giai đoạn 2: Data Access & Repositories
- [ ] `LoanRepository`: `findPaged`, `getSummary`, `findByIdWithLock`, `updateStatusOverdue`.
- [ ] `LoanPaymentRepository`: `findByLoanId`, `createAndSaveWithLock`.

### Giai đoạn 3: Nghiệp vụ (LoansService) & Tích hợp Kế toán kép
- [ ] Viết hàm `createLoan`: Transaction ACID + Lock Account + Dual-Record Transaction.
- [ ] Viết hàm `recordPayment`: Transaction ACID + Lock Loan + Lock Account + Dual-Record Transaction + Realtime Socket Notification.
- [ ] Viết hàm `remindLoan`: Kiểm tra rate-limit + gửi Notification qua Socket.IO.
- [ ] Viết các hàm `getLoans`, `getLoanById`, `getSummary`, `updateLoan`, `deleteLoan`.

### Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `LoansController` với 9 endpoints đầy đủ Swagger.
- [ ] Đăng ký `LoansModule` vào `AppModule`.
- [ ] Viết Unit Test cho Service và Controller đạt độ phủ $> 90\%$.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
