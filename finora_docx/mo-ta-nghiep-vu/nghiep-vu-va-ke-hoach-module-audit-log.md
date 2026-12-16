# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE NHẬT KÝ HOẠT ĐỘNG (AUDIT LOGS)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Vai trò trong Hệ sinh thái FINORA
Module **Nhật ký hoạt động (Audit Logs)** đóng vai trò là **"Hộp đen ghi nhận lịch sử biến động"** của toàn bộ hệ thống tài chính cá nhân và cộng tác nhóm:
1. **Minh bạch tài chính trong Ví chung (Shared Wallets)**:
   - Khi nhiều người cùng quản lý 1 ví (Gia đình, Bạn bè, Nhóm du lịch), ai sửa số tiền một khoản chi tiêu, ai xóa một giao dịch, ai điều chỉnh số dư đều được lưu vết chi tiết: *Ai làm, lúc mấy giờ, giá trị cũ là gì, giá trị mới là gì*.
   - Chấm dứt hoàn toàn tình trạng nghi ngờ, đổ lỗi hoặc gian lận số liệu trong nhóm.
2. **Giám sát an ninh tài khoản (Security Auditing)**:
   - Ghi lại các hành vi nhạy cảm: Đăng nhập từ thiết bị lạ/IP lạ, đổi mật khẩu, kích hoạt/vô hiệu hóa 2FA, đổi mã PIN ví.
3. **Truy vết và phục hồi khi xảy ra sự cố (Traceability & Dispute Resolution)**:
   - Hỗ trợ đối soát và tra cứu khi người dùng phát hiện số dư tài khoản bị lệch bất thường.
4. **Quyền riêng tư & Phân quyền truy cập (Privacy & Authorization)**:
   - **Người dùng cá nhân**: Chỉ được xem lịch sử hoạt động của chính mình và lịch sử các ví chung mà mình tham gia.
   - **Chủ ví (Wallet Owner)**: Được xem toàn bộ lịch sử biến động của tất cả các thành viên phát sinh trong phạm vi ví đó.

---

### 1.2. Phân loại Sự kiện Ghi log (`Action` & `EntityType`)

Hệ thống quy chuẩn các nhóm hành động cần ghi nhận vào bảng `audit_logs`:

| Nhóm nghiệp vụ | `entityType` | Các hành động (`action`) | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- | :--- |
| **Bảo mật & Tài khoản** | `USER` / `AUTH` | `LOGIN`, `LOGOUT`, `PASSWORD_CHANGE`, `PROFILE_UPDATE` | Giám sát an ninh đăng nhập & xác thực |
| **Tài chính: Giao dịch** | `TRANSACTION` | `CREATE`, `UPDATE`, `DELETE` | Lưu vết tạo, sửa số tiền/danh mục, xóa giao dịch |
| **Tài chính: Điều chỉnh**| `ACCOUNT` | `ADJUST_BALANCE`, `ARCHIVE`, `UNARCHIVE`, `DELETE` | Đối soát số dư bị lệch, lưu trữ/xóa tài khoản |
| **Tài chính: Chuyển tiền**| `TRANSFER` | `CREATE`, `CANCEL` | Dòng tiền luân chuyển giữa các ví/tài khoản |
| **Ví chung & Cộng tác** | `WALLET` / `WALLET_MEMBER` | `MEMBER_INVITE`, `MEMBER_ACCEPT`, `MEMBER_ROLE_CHANGE`, `MEMBER_REMOVE`, `WALLET_UPDATE`, `WALLET_DELETE` | Mọi biến động quyền hạn và nhân sự trong ví chung |
| **Vay / Nợ** | `LOAN` / `LOAN_PAYMENT` | `CREATE`, `UPDATE`, `RECORD_PAYMENT`, `UNLINK_COUNTERPARTY`, `DELETE` | Lịch sử vay mượn và thanh toán nợ |
| **Ngân sách** | `BUDGET` | `CREATE`, `UPDATE_LIMIT`, `ROLLOVER_EXECUTE`, `DELETE` | Biến động hạn mức chi tiêu định kỳ |

---

### 1.3. Cơ chế Kỹ thuật: Ghi log Bất đồng bộ (Non-blocking Asynchronous Logging)

> [!IMPORTANT]
> **Nguyên tắc Hiệu năng (Performance Principle)**:
> Ghi log **tuyệt đối không được làm chậm** (block) thời gian phản hồi của các request giao dịch nghiệp vụ chính. 

* **Kiến trúc áp dụng**:
  - Module cung cấp `AuditLogsService.recordLog(data: CreateAuditLogDto)` thực thi ngầm.
  - Hỗ trợ bắt giữ:
    - `oldValue`: Snapshot dữ liệu JSON của entity trước khi sửa/xóa.
    - `newValue`: Snapshot dữ liệu JSON của entity sau khi tạo/sửa.
    - `ipAddress`: Trích xuất từ `X-Forwarded-For` hoặc `req.socket.remoteAddress`.
    - `userAgent`: Chuỗi Client User-Agent (Web browser, iOS, Android app).

---

## 2. DANH SÁCH TỔNG QUÁT 4 APIS

```
[Màn hình Lịch sử Hoạt động / Audit Log] ──► 1. GET  /api/v1/audit-logs (Lọc, tìm kiếm, phân trang)
  ├── Nút "Xuất file báo cáo" ──────────────► 2. GET  /api/v1/audit-logs/export (Xuất CSV/Excel)
  └── Nút "Xem chi tiết bản ghi" ──────────► 3. GET  /api/v1/audit-logs/:id (So sánh diff trước/sau)
                                                 │
[Màn hình Chi tiết Giao dịch / Ví / Khoản nợ]
  └── Tab "Lịch sử biến động đối tượng" ────► 4. GET  /api/v1/audit-logs/entities/:entityType/:entityId
```

---

## 3. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `GET /api/v1/audit-logs` — Lấy danh sách lịch sử hoạt động

* **Mô tả nghiệp vụ**: Truy vấn danh sách nhật ký kiểm toán với các bộ lọc linh hoạt (theo thời gian, loại hành động, loại đối tượng, người thực hiện). Dữ liệu trả về ở định dạng tinh gọn tối ưu cho hiển thị danh sách dạng Timeline.
* **Ngữ cảnh sử dụng trên UI**:
  - Màn hình **"Lịch sử hoạt động"** trong Cài đặt bảo mật cá nhân.
  - Tab **"Nhật ký ví"** trong màn hình Quản lý Ví chung (Shared Wallet).
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).
  - Nếu query theo `walletId`: User phải là thành viên của ví (Owner/Editor/Viewer).
  - Nếu không truyền `walletId`: Mặc định chỉ trả về log do chính `userId` hiện tại thực hiện.

#### Input Specification
* **Query Parameters (`AuditLogQueryDto`)**:
  | Tham số | Kiểu | Bắt buộc | Mặc định | Mô tả |
  | :--- | :--- | :---: | :---: | :--- |
  | `walletId` | UUID | Không | - | Lọc log thuộc phạm vi một ví chung cụ thể |
  | `entityType` | String | Không | - | Lọc theo loại đối tượng (`TRANSACTION`, `ACCOUNT`, `WALLET_MEMBER`...) |
  | `action` | String | Không | - | Lọc theo hành động (`CREATE`, `UPDATE`, `DELETE`, `LOGIN`...) |
  | `startDate` | Date String | Không | - | Ngày bắt đầu (ISO 8601, ví dụ: `2026-10-01`) |
  | `endDate` | Date String | Không | - | Ngày kết thúc (ISO 8601, ví dụ: `2026-10-31`) |
  | `page` | Number | Không | `1` | Trang hiện tại (tối thiểu 1) |
  | `limit` | Number | Không | `20` | Số lượng mục trên 1 trang (1 - 100) |

#### Logic xử lý Step-by-Step
1. Xác thực người dùng qua JWT.
2. Kiểm tra phân quyền:
   - Nếu có truyền `walletId`: Gọi `WalletsService.getMemberRole(walletId, userId)`. Nếu không có quyền $\rightarrow$ Ném `WalletAccessDeniedException` (403).
   - Nếu không truyền `walletId`: Áp điều kiện lọc an toàn `userId = :currentUserId`.
3. Xây dựng truy vấn TypeORM QueryBuilder:
   - `SELECT` các trường tinh gọn: `id`, `userId`, `action`, `entityType`, `entityId`, `ipAddress`, `createdAt`.
   - `LEFT JOIN` với bảng `users` để lấy tên hiển thị `fullName`, `avatar` của người thực hiện hành động.
   - Áp các bộ lọc tùy chọn: `entityType`, `action`, khoảng ngày `createdAt BETWEEN :startDate AND :endDate`.
   - Sắp xếp: `createdAt DESC` (mới nhất lên trước).
   - Phân trang: `.skip((page - 1) * limit).take(limit)`.
4. Trả về kết quả phân trang chuẩn `PaginatedResponse.of(items, total, page, limit)`.

#### Output Specification (HTTP 200 OK - Tinh gọn)
```json
{
  "items": [
    {
      "id": "b1a2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
      "userId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
      "userName": "Hoàng Văn Minh",
      "userAvatar": "https://cdn.finora.app/avatars/minh.jpg",
      "action": "UPDATE",
      "entityType": "TRANSACTION",
      "entityId": "d8e9f0a1-b2c3-4d5e-6f7a-8b9c0d1e2f3a",
      "summary": "Đã cập nhật số tiền giao dịch từ 200.000₫ thành 500.000₫",
      "ipAddress": "14.232.208.55",
      "createdAt": "2026-10-18T10:15:30.000Z"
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

### API 2: `GET /api/v1/audit-logs/:id` — Xem chi tiết 1 bản ghi kiểm toán (Diff View)

* **Mô tả nghiệp vụ**: Lấy toàn bộ thông tin chi tiết của một bản ghi audit log, bao gồm giá trị trước khi sửa (`oldValue`) và giá trị sau khi sửa (`newValue`), phục vụ hiển thị màn hình đối chiếu thay đổi (Before vs After).
* **Ngữ cảnh sử dụng trên UI**: Khi người dùng nhấn vào 1 dòng trong danh sách lịch sử để xem chi tiết: *"Ai đã sửa cái gì, thay đổi từ giá trị nào sang giá trị nào"*.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). User phải là chủ nhân của bản ghi log hoặc có quyền Owner/Editor trên ví sở hữu đối tượng đó.

#### Logic xử lý Step-by-Step
1. Tìm kiếm bản ghi trong bảng `audit_logs` theo `id` kèm thông tin `user`.
2. Nếu không tìm thấy $\rightarrow$ Ném `AuditLogNotFoundException` (404).
3. Kiểm tra quyền xem:
   - Nếu `log.userId === currentUser.id` $\rightarrow$ Cho phép xem.
   - Nếu log thuộc về 1 đối tượng trong ví chung $\rightarrow$ Kiểm tra người dùng có quyền trong ví đó không.
   - Nếu không thỏa mãn $\rightarrow$ Ném `AuditLogAccessDeniedException` (403).
4. Tính toán danh sách các trường bị thay đổi (Changed Fields Diff):
   - So sánh từng key trong `oldValue` và `newValue`.
   - Trả về danh sách diff: `field`, `from`, `to`.
5. Trả về `AuditLogDetailResponseDto`.

#### Output Specification (HTTP 200 OK)
```json
{
  "id": "b1a2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
  "userId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "userName": "Hoàng Văn Minh",
  "action": "UPDATE",
  "entityType": "TRANSACTION",
  "entityId": "d8e9f0a1-b2c3-4d5e-6f7a-8b9c0d1e2f3a",
  "ipAddress": "14.232.208.55",
  "userAgent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15",
  "oldValue": {
    "amount": 200000,
    "categoryId": "cat-food-01",
    "note": "Ăn trưa bún chả"
  },
  "newValue": {
    "amount": 500000,
    "categoryId": "cat-food-01",
    "note": "Ăn trưa liên hoan nhóm (Minh bù thêm tiền)"
  },
  "diff": [
    {
      "field": "amount",
      "from": 200000,
      "to": 500000
    },
    {
      "field": "note",
      "from": "Ăn trưa bún chả",
      "to": "Ăn trưa liên hoan nhóm (Minh bù thêm tiền)"
    }
  ],
  "createdAt": "2026-10-18T10:15:30.000Z"
}
```

---

### API 3: `GET /api/v1/audit-logs/entities/:entityType/:entityId` — Lấy lịch sử biến động riêng của 1 đối tượng

* **Mô tả nghiệp vụ**: Lấy toàn bộ dòng thời gian (Timeline) các lần tạo, sửa, đổi trạng thái của duy nhất một đối tượng cụ thể (ví dụ: xem toàn bộ lịch sử các lần sửa của Giao dịch #123 từ lúc tạo đến giờ).
* **Ngữ cảnh sử dụng trên UI**: Tab **"Lịch sử chỉnh sửa"** nằm bên trong màn hình Chi tiết Giao dịch hoặc Chi tiết Khoản nợ.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Logic xử lý Step-by-Step
1. Kiểm tra quyền truy cập của người dùng trên đối tượng `entityId` tương ứng.
2. Truy vấn bảng `audit_logs` với điều kiện `entityType = :entityType AND entityId = :entityId`.
3. Sắp xếp theo `createdAt DESC`.
4. Trả về mảng danh sách lịch sử biến động.

#### Output Specification (HTTP 200 OK)
```json
{
  "entityType": "TRANSACTION",
  "entityId": "d8e9f0a1-b2c3-4d5e-6f7a-8b9c0d1e2f3a",
  "timeline": [
    {
      "id": "log-02",
      "action": "UPDATE",
      "actorName": "Hoàng Văn Minh",
      "description": "Thay đổi số tiền từ 200.000₫ sang 500.000₫",
      "createdAt": "2026-10-18T10:15:30.000Z"
    },
    {
      "id": "log-01",
      "action": "CREATE",
      "actorName": "Nguyễn Thị An",
      "description": "Tạo mới giao dịch với số tiền 200.000₫",
      "createdAt": "2026-10-18T09:00:00.000Z"
    }
  ]
}
```

---

### API 4: `GET /api/v1/audit-logs/export` — Xuất dữ liệu kiểm toán ra file CSV / Excel

* **Mô tả nghiệp vụ**: Cho phép xuất nhật ký hoạt động trong một khoảng thời gian ra file định dạng CSV hoặc bảng tính Excel phục vụ lưu trữ, báo cáo kế toán hoặc đối soát pháp lý.
* **Ngữ cảnh sử dụng trên UI**: Nút **"Xuất báo cáo hoạt động (Export CSV)"** trên màn hình Lịch sử hoạt động.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Đối với ví chung, chỉ `OWNER` hoặc `EDITOR` mới có quyền xuất file.

#### Input Specification
* **Query Parameters (`ExportAuditLogQueryDto`)**:
  - `walletId` (UUID, tùy chọn).
  - `startDate` (ISO Date, bắt buộc): Không quá 90 ngày so với `endDate` để chống quá tải server.
  - `endDate` (ISO Date, bắt buộc).
  - `format`: `'csv'` (mặc định) hoặc `'xlsx'`.

#### Logic xử lý Step-by-Step
1. Kiểm tra điều kiện khoảng thời gian: `endDate - startDate <= 90 ngày`. Nếu quá 90 ngày $\rightarrow$ Ném `BadRequestException` (400): *"Khoảng thời gian xuất báo cáo tối đa là 90 ngày"*.
2. Truy vấn dữ liệu log thỏa mãn điều kiện lọc.
3. Chuyển đổi dữ liệu sang định dạng CSV có UTF-8 BOM (để mở bằng Excel tiếng Việt không bị lỗi font):
   - Cột: `Thời gian`, `Người thực hiện`, `Hành động`, `Đối tượng`, `Chi tiết thay đổi`, `Địa chỉ IP`.
4. Thiết lập Response Headers:
   ```http
   Content-Type: text/csv; charset=utf-8
   Content-Disposition: attachment; filename="audit_logs_20261018.csv"
   ```
5. Stream dữ liệu trả về cho client tải file trực tiếp.

---

## 4. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `AuditLogNotFoundException` | 404 | *"Không tìm thấy bản ghi nhật ký hoạt động"* | `id` log không tồn tại |
| `AuditLogAccessDeniedException` | 403 | *"Bạn không có quyền xem nhật ký hoạt động này"* | Xem log của ví/người khác |
| `ExportDateRangeExceededException` | 400 | *"Khoảng thời gian xuất dữ liệu tối đa là 90 ngày"* | `endDate - startDate > 90 days` |
| `InvalidExportFormatException` | 400 | *"Định dạng xuất file phải là csv hoặc xlsx"* | Truyền format không hợp lệ |

---

## 5. HƯỚNG DẪN TÍCH HỢP LIÊN MODULE (CROSS-MODULE INTEGRATION)

Để các module khác (`Transactions`, `Accounts`, `Wallets`, `Loans`) ghi nhận audit log dễ dàng mà không làm rối code nghiệp vụ, `AuditLogsService` cung cấp phương thức dùng chung:

```typescript
// Trong TransactionsService, AccountsService...
await this.auditLogsService.record({
  userId: currentUser.id,
  action: 'UPDATE',
  entityType: 'TRANSACTION',
  entityId: tx.id,
  oldValue: { amount: oldTx.amount, note: oldTx.note },
  newValue: { amount: newTx.amount, note: newTx.note },
  ipAddress: clientIp,
  userAgent: userAgentString,
});
```

> **Lưu ý**: Lệnh ghi log này được bọc trong `try...catch` ngầm (hoặc bắn qua `EventEmitter2`), nếu có lỗi ghi log thì **không bao giờ được làm rollback** giao dịch tài chính chính của người dùng.

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### 📋 Giai đoạn 1: DTOs, Mappers & Exceptions
- [ ] Tạo các exceptions: `audit-log.exception.ts`.
- [ ] Tạo DTOs:
  - Request: `audit-log-query.dto.ts`, `export-audit-log-query.dto.ts`, `record-audit-log.dto.ts`.
  - Response: `audit-log-response.dto.ts`, `audit-log-detail-response.dto.ts`, `entity-timeline-response.dto.ts`.
- [ ] Tạo `AuditLogMapper`: Chuyển đổi entity sang response DTO và tự động tính toán diff giữa `oldValue` và `newValue`.

### 📋 Giai đoạn 2: Repository & Service Layer
- [ ] Tạo `AuditLogRepository`:
  - `findPaged(query, allowedUserIds, walletId)`: Truy vấn tối ưu index `idx_audit_logs_action`, `idx_audit_logs_entity_type`.
  - `findByEntity(entityType, entityId)`: Lấy lịch sử biến động đối tượng.
- [ ] Triển khai `AuditLogsService`:
  - `record(dto)`: Phương thức ghi log bất đồng bộ non-blocking.
  - `getLogs(userId, query)`: Lấy danh sách có phân quyền.
  - `getLogById(userId, id)`: Lấy chi tiết kèm diff.
  - `getEntityTimeline(userId, entityType, entityId)`: Lấy timeline của 1 đối tượng.
  - `exportLogs(userId, query)`: Stream file CSV UTF-8.

### 📋 Giai đoạn 3: Controller & Swagger Documentation
- [ ] Tạo `AuditLogsController` với prefix `/api/v1/audit-logs`, `@UseGuards(JwtAuthGuard)`.
- [ ] Cấu hình Swagger metadata đầy đủ cho cả 4 endpoints.
- [ ] Export `AuditLogsService` trong `AuditLogsModule` để các module khác import dùng.

### 📋 Giai đoạn 4: Kiểm thử (Unit Tests)
- [ ] Viết bộ test suite cho `AuditLogsService` (kiểm tra phân quyền, lọc ngày, tính diff).
- [ ] Viết test suite cho `AuditLogsController`.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
