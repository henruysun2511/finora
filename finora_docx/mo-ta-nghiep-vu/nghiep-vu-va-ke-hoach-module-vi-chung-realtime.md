# KẾ HOẠCH & MÔ TẢ NGHIỆP VỤ: VÍ CHUNG REALTIME (SHARED WALLET COLLABORATION)

---

## 1. TỔNG QUAN & BỐI CẢNH NGHIỆP VỤ

### 1.1. Mục tiêu
Module **Ví chung (Shared Wallet Collaboration)** trong hệ sinh thái Finora cho phép nhiều người dùng (vợ chồng, gia đình, nhóm bạn cùng phòng, hội nhóm du lịch, ban quản lý quỹ nhóm) cùng quản lý một quỹ tiền tệ chung một cách minh bạch, an toàn và tức thời (Realtime).

### 1.2. Các trụ cột nghiệp vụ cốt lõi
1. **Kiến trúc dữ liệu phân tầng**:
   - `Wallet`: Lưu thông tin chung của quỹ (tên, icon, tiền tệ mặc định, cờ `isShared = true`).
   - `Account`: Các tài khoản thực tế cấu thành ví (Tiền mặt, Tài khoản ngân hàng số 1, Tài khoản ngân hàng số 2...). Tiền luôn nằm ở `Account`.
   - `WalletMember`: Liên kết nhiều-nhiều giữa `Wallet` và `User`, xác định quyền hạn (`role`) và trạng thái tham gia (`status`).
2. **Cập nhật số dư ACID & Phòng chống xung đột (Concurrency Control)**:
   - Nhiều thành viên có thể cùng phát sinh chi tiêu tại một thời điểm (ví dụ: vợ đi siêu thị, chồng đổ xăng).
   - Sử dụng **Pessimistic Lock (`SELECT FOR UPDATE`)** tại cấp `Account` để đảm bảo số dư không bao giờ bị âm ngoài hạn mức hoặc ghi đè sai lệch dữ liệu.
3. **Đồng bộ hóa tức thời (Realtime Synchronous)**:
   - Sử dụng Socket.IO Gateway phòng riêng theo ví (`room: wallet_{walletId}`).
   - Bất kỳ thao tác chi tiêu, nạp tiền, nạp ngân sách, mời thành viên hay đổi quyền đều phát tín hiệu realtime đến toàn bộ thành viên đang online để UI cập nhật số dư ngay tức thì mà không cần F5/kéo tải lại.

---

## 2. MA TRẬN PHÂN QUYỀN THÀNH VIÊN VÍ (RBAC TINH GỌN: 3 ROLES)

Hệ thống tinh gọn tối đa thành 3 cấp độ vai trò trong `WalletMemberRole` (`OWNER`, `EDITOR`, `VIEWER`), đảm bảo trải nghiệm trực quan, không rườm rà:

| Quyền hạn / Hành động | `OWNER` (Chủ ví) | `EDITOR` (Thành viên ghi chép) | `VIEWER` (Chỉ xem) |
| :--- | :---: | :---: | :---: |
| **Xóa ví / Chuyển quyền Chủ ví** | ✅ | ❌ | ❌ |
| **Chỉnh sửa thông tin ví (Tên, Icon)** | ✅ | ❌ | ❌ |
| **Mời thành viên mới** | ✅ | ❌ | ❌ |
| **Phân quyền lại thành viên** | ✅ | ❌ | ❌ |
| **Xóa thành viên khỏi ví** | ✅ | ❌ | ❌ |
| **Tự rời khỏi ví (Leave)** | ❌ *(Phải chuyển giao Owner trước)* | ✅ | ✅ |
| **Tạo / Sửa / Xóa Tài khoản con (`Account`)** | ✅ | ❌ | ❌ |
| **Ghi nhận thu nhập / chi tiêu (`Transaction`)** | ✅ | ✅ | ❌ |
| **Thiết lập / Chỉnh sửa Ngân sách (`Budget`)** | ✅ | ❌ | ❌ |
| **Xem số dư & lịch sử giao dịch** | ✅ | ✅ | ✅ |
| **Xuất báo cáo tài chính ví** | ✅ | ✅ | ✅ |

---

## 3. CÁC QUY TRÌNH NGHIỆP VỤ CHI TIẾT

### 3.1. Quy trình Mời thành viên tham gia ví (`Invite Member`)
1. `OWNER` hoặc `ADMIN` gửi lời mời bằng `email` hoặc `userId` (ưu tiên chọn từ danh sách Bạn bè - Friends).
2. Hệ thống kiểm tra:
   - Người được mời phải tồn tại trong hệ thống.
   - Người được mời chưa phải là thành viên ví (`status = ACCEPTED` hoặc `PENDING`).
   - Vai trò được gán ban đầu (mặc định là `VIEWER` hoặc `EDITOR`).
3. Tạo bản ghi `wallet_members` với `status = PENDING`.
4. Hệ thống:
   - Lưu thông báo `WALLET_INVITE` vào cơ sở dữ liệu.
   - Bắn thông báo Socket Realtime tới người được mời: `notification:received`.

### 3.2. Quy trình Phản hồi lời mời (`Accept / Reject Invite`)
- **Chấp nhận (`ACCEPT`)**:
  - Cập nhật `wallet_members.status = ACCEPTED`, gán `joinedAt = NOW()`.
  - Bật cờ `wallets.isShared = true` (nếu trước đó ví đang là ví cá nhân).
  - Người dùng chính thức được quyền truy cập tài khoản, ngân sách và giao dịch của ví.
  - Bắn event Socket `wallet:member_joined` vào room ví để thông báo cho các thành viên khác.
- **Từ chối (`REJECT`)**:
  - Xóa bản ghi `wallet_members` khỏi cơ sở dữ liệu hoặc chuyển `status = REJECTED`.

### 3.3. Quy trình Chi tiêu / Thu tiền Realtime (`Transaction & Balance Sync`)
1. Thành viên có quyền ghi (`OWNER`, `EDITOR`) tạo giao dịch chi tiêu:
   - Kiểm tra quyền truy cập ví (`assertWalletAccess`).
   - Mở DB Transaction ACID, khóa dòng `Account` bằng `SELECT FOR UPDATE`.
   - Trừ số dư tài khoản, lưu `Transaction`.
   - Đồng bộ hạn mức ngân sách (`budgetsService.syncTransactionChange`).
2. **Sau khi DB Transaction commit thành công**:
   - Tính toán lại tổng tài sản mới nhất của ví (`totalBalance`).
   - Server phát sự kiện Socket vào room `wallet_{walletId}`:
     ```json
     {
       "event": "wallet:balance_updated",
       "data": {
         "walletId": "uuid-wallet",
         "accountId": "uuid-account",
         "transactionId": "uuid-transaction",
         "type": "EXPENSE",
         "amount": 200000,
         "actor": {
           "id": "uuid-user-a",
           "name": "Nguyễn Văn A",
           "avatar": "url-avatar"
         },
         "accountBalanceAfter": 1800000,
         "walletTotalBalance": 5800000,
         "categoryName": "Ăn uống",
         "note": "Ăn trưa cả nhóm",
         "timestamp": "2026-10-19T08:30:00.000Z"
       }
     }
     ```
   - Tất cả các app/web client của thành viên ví đang mở sẽ lập tức nhảy số dư mới và hiện popup/toast nhỏ: *"Nguyễn Văn A vừa chi 200.000đ (Ăn uống)"*.

### 3.4. Quy trình Rời ví & Chuyển quyền Chủ ví (`Leave & Transfer Ownership`)
- **Rời ví (`Leave Wallet`)**:
  - `OWNER` **không được phép** rời ví nếu là chủ duy nhất. `OWNER` bắt buộc phải chuyển quyền cho thành viên khác trước.
  - Các vai trò khác (`EDITOR`, `VIEWER`) được phép tự rời ví bất cứ lúc nào.
- **Xóa thành viên (`Kick Member`)**:
  - Chỉ duy nhất `OWNER` mới có quyền xóa thành viên khỏi ví.
  - Khi thành viên bị xóa, token truy cập ví lập tức bị thu hồi quyền qua `assertWalletAccess`.

---

## 4. THIẾT KẾ WEBSOCKET / REALTIME GATEWAY

### 4.1. Kiến trúc Socket Gateway
- Tích hợp vào Gateway hiện có (`NotificationGateway` hoặc tạo `WalletGateway` chuyên biệt).
- **Phòng (Rooms)**: Mỗi ví đại diện bởi một room: `wallet_{walletId}`.
- Khi người dùng đăng nhập và kết nối Socket:
  - Client join vào các rooms của những ví mà họ đang là thành viên `ACCEPTED`: `socket.join("wallet_" + walletId)`.
  - Khi rời khỏi ví hoặc bị xóa, server tự động remove client khỏi room.

### 4.2. Danh sách các sự kiện Realtime (Realtime Events)

| Sự kiện (Event) | Hướng truyền | Đối tượng nhận | Dữ liệu kèm theo |
| :--- | :--- | :--- | :--- |
| `wallet:balance_updated` | Server -> Client | Cả phòng ví | `walletId`, `accountId`, `type`, `amount`, `actor`, `newBalance`, `category` |
| `wallet:member_invited` | Server -> Client | Người được mời | `walletId`, `walletName`, `invitedBy`, `role` |
| `wallet:member_joined` | Server -> Client | Cả phòng ví | `walletId`, `member`: `{ id, fullName, avatar, role }` |
| `wallet:member_role_updated` | Server -> Client | Cả phòng ví | `walletId`, `userId`, `newRole`, `updatedBy` |
| `wallet:member_removed` | Server -> Client | Cả phòng ví | `walletId`, `removedUserId`, `action`: `'KICKED' \| 'LEFT'` |
| `wallet:budget_alert` | Server -> Client | Cả phòng ví | `walletId`, `budgetId`, `percentage`, `alertType` (`WARNING`/`EXCEEDED`) |

---

## 5. THIẾT KẾ RESTFUL APIS CHO VÍ CHUNG

Tất cả các API dưới đây được tích hợp vào **`WalletsModule`** (Controller: [wallets.controller.ts](file:///f:/Project/FINORA/finora_be/src/modules/wallets/wallets.controller.ts) hoặc tách `wallet-members.controller.ts` dưới prefix `/wallets`):

### 5.1. Mời thành viên vào ví
- **Endpoint**: `POST /api/v1/wallets/:id/members/invite`
- **Quyền**: Chỉ `OWNER` của ví.
- **Body**:
  ```json
  {
    "email": "friend@gmail.com",
    "role": "editor" // 'editor' | 'viewer'
  }
  ```
- **Response**: `201 Created`
  ```json
  {
    "success": true,
    "statusCode": 201,
    "message": "Gửi lời mời tham gia ví thành công",
    "data": {
      "id": "uuid-member-invite",
      "walletId": "uuid-wallet",
      "userId": "uuid-invited-user",
      "role": "editor",
      "status": "pending",
      "createdAt": "2026-10-19T08:30:00.000Z"
    }
  }
  ```

### 5.2. Chấp nhận lời mời tham gia ví
- **Endpoint**: `POST /api/v1/wallets/:id/members/accept`
- **Quyền**: Người dùng nhận lời mời.
- **Response**: `200 OK` (Trả về thông tin ví đã tham gia).

### 5.3. Từ chối lời mời tham gia ví
- **Endpoint**: `POST /api/v1/wallets/:id/members/reject`
- **Quyền**: Người dùng nhận lời mời.
- **Response**: `200 OK`.

### 5.4. Lấy danh sách thành viên trong ví
- **Endpoint**: `GET /api/v1/wallets/:id/members`
- **Quyền**: Bất kỳ thành viên nào trong ví (`OWNER`, `EDITOR`, `VIEWER`).
- **Response**: `200 OK`
  ```json
  {
    "success": true,
    "statusCode": 200,
    "data": [
      {
        "userId": "uuid-owner",
        "fullName": "Trần Văn Chủ",
        "email": "chu@gmail.com",
        "avatar": "url",
        "role": "owner",
        "status": "accepted",
        "joinedAt": "2026-01-01T00:00:00.000Z"
      },
      {
        "userId": "uuid-member-1",
        "fullName": "Nguyễn Thị Vợ",
        "email": "vo@gmail.com",
        "avatar": "url",
        "role": "editor",
        "status": "accepted",
        "joinedAt": "2026-02-15T10:00:00.000Z"
      }
    ]
  }
  ```

### 5.5. Cập nhật vai trò thành viên
- **Endpoint**: `PATCH /api/v1/wallets/:id/members/:userId/role`
- **Quyền**: Chỉ `OWNER`.
- **Body**:
  ```json
  {
    "role": "viewer" // 'editor' | 'viewer'
  }
  ```
- **Response**: `200 OK`.

### 5.6. Chuyển quyền Chủ sở hữu (Transfer Ownership)
- **Endpoint**: `POST /api/v1/wallets/:id/transfer-ownership`
- **Quyền**: Chỉ duy nhất `OWNER` hiện tại.
- **Body**:
  ```json
  {
    "newOwnerId": "uuid-target-member"
  }
  ```
- **Xử lý**: Trong 1 DB Transaction, đổi `newOwnerId` thành `OWNER`, chủ cũ chuyển thành `EDITOR`.
- **Response**: `200 OK`.

### 5.7. Xóa thành viên khỏi ví (Kick)
- **Endpoint**: `DELETE /api/v1/wallets/:id/members/:userId`
- **Quyền**: Chỉ `OWNER`.
- **Response**: `200 OK`.

### 5.8. Tự rời khỏi ví (Leave Wallet)
- **Endpoint**: `POST /api/v1/wallets/:id/leave`
- **Quyền**: Thành viên trong ví (Ngoại trừ `OWNER`).
- **Response**: `200 OK`.

---

## 6. KẾ HOẠCH TRIỂN KHAI THEO CÁC BƯỚC

### Giai đoạn 1: DTOs & Validation
- [x] Đã có Entity `Wallet` và `WalletMember`.
- [ ] Tạo DTOs:
  - `InviteWalletMemberDto` (`email` / `userId`, `role`).
  - `UpdateWalletMemberRoleDto` (`role`).
  - `TransferOwnershipDto` (`newOwnerId`).
  - `WalletMemberResponseDto`.

### Giai đoạn 2: Service Logic & ACID Transaction
- [ ] Cập nhật `WalletsService`:
  - `inviteMember`: Kiểm tra trùng lặp, tạo `WalletMember` PENDING, bắn notification.
  - `acceptInvite` & `rejectInvite`: Kích hoạt trạng thái, cập nhật `isShared = true`.
  - `updateMemberRole`: Phân quyền RBAC chặt chẽ (không cho Admin sửa Owner).
  - `transferOwnership`: Chuyển quyền an toàn trong DB transaction.
  - `removeMember` & `leaveWallet`: Xử lý dọn dẹp và thu hồi quyền.

### Giai đoạn 3: WebSocket Realtime Sync
- [ ] Xây dựng hoặc tích hợp vào `NotificationGateway` / `WalletGateway`:
  - Khởi tạo phòng `wallet_{walletId}` khi client kết nối.
  - Tích hợp hook vào `TransactionsService`: Mỗi khi `createTransaction`, `updateTransaction` hoặc `deleteTransaction` trên tài khoản của ví chung, tự động gọi `walletGateway.broadcastBalanceUpdate(walletId, payload)`.

### Giai đoạn 4: Controller & Permissions
- [ ] Tạo `WalletMembersController` với prefix `@Controller('wallets/:walletId/members')`.
- [ ] Tích hợp Swagger Documentation chuẩn và `PermissionsGuard`.

### Giai đoạn 5: Kiểm thử (Unit Test & E2E)
- [ ] Viết bộ test `wallets.service.spec.ts` kiểm tra:
  - Quy tắc RBAC: Owner chuyển quyền, Admin không sửa được Owner.
  - Chặn Owner tự rời ví khi chưa chuyển giao.
  - Kiểm tra broadcast realtime khi số dư ví chung biến động.
