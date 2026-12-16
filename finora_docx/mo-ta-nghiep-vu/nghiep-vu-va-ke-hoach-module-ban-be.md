# TÀI LIỆU NGHIỆP VỤ & KẾ HOẠCH TRIỂN KHAI MODULE BẠN BÈ (FRIENDS MANAGEMENT)

---

## 1. TỔNG QUAN NGHIỆP VỤ (BUSINESS OVERVIEW)

### 1.1. Vai trò trong Hệ sinh thái FINORA
Module **Bạn bè (Friends)** là nền tảng cốt lõi kết nối các tính năng cộng tác và mạng xã hội tài chính trong FINORA:
1. **Chia sẻ Ví chung (Shared Wallets)**: Mời bạn bè cùng quản lý quỹ chi tiêu gia đình/nhóm.
2. **Chia hóa đơn (Expense Split)**: Lựa chọn bạn bè trong danh bạ để phân chia tiền ăn uống, du lịch.
3. **Bảng tin hoạt động (Feed)**: Xem các bài đăng, giao dịch được bạn bè chia sẻ công khai (`visibility = FRIENDS`).
4. **Trò chuyện trực tiếp (Direct Messages)**: Nhắn tin trao đổi riêng tư và nhắc nợ nhẹ nhàng.

---

## 2. QUY TẮC NGHIỆP VỤ & MÁY TRẠNG THÁI (STATE MACHINE)

### 2.1. Vòng đời Trạng thái Quan hệ (`FriendshipStatus`)

Bảng `friendships` sử dụng 4 trạng thái:
- `PENDING`: Lời mời kết bạn đang chờ người nhận phản hồi.
- `ACCEPTED`: Hai người dùng đã chính thức là bạn bè của nhau (quan hệ 2 chiều).
- `REJECTED`: Người nhận từ chối lời mời kết bạn.
- `BLOCKED`: Một người dùng chặn người kia (không cho phép tìm kiếm, nhắn tin, xem bài).

```
                      [A gửi lời mời cho B]
                                │
                                ▼
                           ┌─────────┐
                           │ PENDING │
                           └────┬────┘
                 ┌──────────────┼──────────────┐
                 │ B Đồng ý     │ B Từ chối    │ B hoặc A Chặn
                 ▼              ▼              ▼
           ┌──────────┐   ┌──────────┐   ┌─────────┐
           │ ACCEPTED │   │ REJECTED │   │ BLOCKED │
           └────┬─────┘   └──────────┘   └────┬────┘
                │                             │
                │ A hoặc B Hủy kết bạn        │ Bỏ chặn (Unblock)
                ▼                             ▼
          [Xóa quan hệ]                 [Xóa quan hệ / Bình thường]
```

---

### 2.2. Các Ràng buộc Nghiệp vụ Cốt lõi (Business Constraints)

1. **Không tự kết bạn với chính mình**:
   $$\text{requesterId} \ne \text{addresseeId}$$
2. **Tính đối xứng 2 chiều (Bidirectional Symmetry)**:
   - Khi A và B là bạn bè (`ACCEPTED`), cả hai đều nhìn thấy nhau trong danh sách bạn bè.
   - Khi truy vấn bạn bè của User $X$: Tìm các bản ghi thỏa mãn:
     $$(\text{requesterId} = X \lor \text{addresseeId} = X) \land \text{status} = \text{'ACCEPTED'}$$
3. **Ràng buộc trùng lặp (Anti-Spam & Idempotency)**:
   - Nếu A đã gửi lời mời cho B đang `PENDING` $\rightarrow$ Không cho phép gửi thêm lời mời mới.
   - Nếu B cũng gửi lời mời cho A trong lúc A đã gửi $\rightarrow$ Hệ thống tự động chuyển luôn sang trạng thái `ACCEPTED` (Auto-Accept khi có sự đồng thuận từ cả 2 phía).
4. **Ràng buộc Chặn (Block Policy)**:
   - Khi A chặn B (`BLOCKED`):
     - Mối quan hệ bạn bè cũ (nếu có) bị hủy bỏ.
     - B không thể gửi lời mời kết bạn cho A.
     - B không thể tìm thấy A trong công cụ tìm kiếm hoặc xem các giao dịch của A trên Feed.

---

## 3. GIẢI THÍCH CHI TIẾT DANH SÁCH API (KHI NÀO DÙNG TRÊN GIAO DIỆN)

Dưới đây là 9 API được phân chia theo từng thao tác cụ thể của người dùng trên màn hình:

```
[Màn hình Tìm kiếm Bạn bè] ────────► 1. GET  /api/v1/friends/search
[Nút "Kết bạn" trên trang cá nhân] ──► 2. POST /api/v1/friends/request
                                         │
[Màn hình Lời mời kết bạn] ────────► 3. GET  /api/v1/friends/pending-requests
  ├── Nút "Đồng ý" ────────────────► 4. POST /api/v1/friends/request/:id/accept
  └── Nút "Từ chối" ───────────────► 5. POST /api/v1/friends/request/:id/reject
                                         │
[Màn hình Danh sách Bạn bè] ───────► 6. GET  /api/v1/friends
  ├── Nút "Hủy kết bạn" ───────────► 7. DELETE /api/v1/friends/:id
  └── Nút "Chặn người này" ────────► 8. POST /api/v1/friends/:id/block
                                         │
[Màn hình Trang cá nhân User khác] ──► 9. GET  /api/v1/friends/:targetUserId/status
```

---

### Chi tiết từng API:

#### 1. `GET /api/v1/friends/search?query=...` — Tìm kiếm người dùng
* **Khi nào dùng**: Người dùng nhập số điện thoại, email hoặc username vào ô tìm kiếm trên thanh điều hướng để tìm bạn bè.
* **Kết quả trả về**: Danh sách người dùng phù hợp kèm trạng thái quan hệ hiện tại (đã là bạn, đang chờ duyệt, hay người lạ) để giao diện hiển thị đúng nút bấm (*"Kết bạn"*, *"Đã gửi lời mời"*, hoặc *"Bạn bè"*).

#### 2. `POST /api/v1/friends/request` — Gửi lời mời kết bạn
* **Khi nào dùng**: Khi bấm nút **"Kết bạn"** trên trang cá nhân của người khác.
* **Payload**: `{ "targetUserId": "uuid-nguoi-nhan" }`
* **Hành động hệ thống**:
  - Tạo bản ghi trong `friendships` với `status = 'PENDING'`.
  - **Tự động kích hoạt Notification**: Bắn thông báo realtime `FRIEND_REQUEST` qua Socket.IO tới người nhận (*"Minh vừa gửi cho bạn một lời mời kết bạn"*).

#### 3. `GET /api/v1/friends/pending-requests` — Xem lời mời đang chờ
* **Khi nào dùng**: Khi người dùng bấm vào tab **"Lời mời kết bạn"** để xem ai đang muốn kết bạn với mình.
* **Phân biệt 2 luồng**:
  - `type = received` (Mặc định): Danh sách người khác gửi đến cho mình (để mình bấm Đồng ý/Từ chối).
  - `type = sent`: Danh sách lời mời mình đã gửi đi mà người ta chưa phản hồi.

#### 4. `POST /api/v1/friends/request/:id/accept` — Chấp nhận kết bạn
* **Khi nào dùng**: Người dùng bấm nút **"Xác nhận" / "Đồng ý"** trước một lời mời kết bạn.
* **Hành động hệ thống**:
  - Chuyển `status = 'ACCEPTED'`, lưu `respondedAt = NOW()`.
  - Hai người chính thức trở thành bạn bè.
  - Gửi thông báo thông báo cho người gửi ban đầu biết lời mời đã được chấp nhận.

#### 5. `POST /api/v1/friends/request/:id/reject` — Từ chối kết bạn
* **Khi nào dùng**: Người dùng bấm nút **"Xóa" / "Từ chối"** lời mời kết bạn.
* **Hành động hệ thống**: Chuyển `status = 'REJECTED'` hoặc xóa bản ghi lời mời để giữ hộp thư sạch sẽ.

#### 6. `GET /api/v1/friends` — Lấy danh bạ bạn bè
* **Khi nào dùng**:
  - Màn hình **"Danh sách Bạn bè"**.
  - Modal **"Chọn người tham gia"** khi tạo hóa đơn chia tiền (`Expense Split`) hoặc mời vào ví chung.
* **Hỗ trợ**: Phân trang (`page`, `limit`), tìm kiếm nhanh bạn bè theo tên/username.

#### 7. `DELETE /api/v1/friends/:id` — Hủy kết bạn (Unfriend)
* **Khi nào dùng**: Khi vào trang cá nhân của bạn bè và chọn **"Hủy kết bạn"**.
* **Hành động hệ thống**: Xóa mềm bản ghi quan hệ bạn bè. Cả hai trở về trạng thái người lạ.

#### 8. `POST /api/v1/friends/:id/block` — Chặn người dùng (Block)
* **Khi nào dùng**: Khi bị làm phiền, người dùng chọn **"Chặn người này"**.
* **Hành động hệ thống**: Đặt `status = 'BLOCKED'`. Ngăn chặn hoàn toàn mọi tương tác chat, chia sẻ feed và chia tiền giữa 2 người.

#### 9. `GET /api/v1/friends/:targetUserId/status` — Kiểm tra trạng thái quan hệ
* **Khi nào dùng**: Khi mở trang cá nhân của một người bất kỳ, Frontend gọi API này để biết nên hiển thị nút gì:
  - `NONE`: Hiển thị nút **"Thêm bạn bè"**.
  - `PENDING_SENT`: Hiển thị nút **"Đã gửi lời mời (Hủy)"**.
  - `PENDING_RECEIVED`: Hiển thị 2 nút **"Đồng ý"** và **"Từ chối"**.
  - `FRIENDS`: Hiển thị nút **"Bạn bè (Nhắn tin / Hủy kết bạn)"**.
  - `BLOCKED`: Hiển thị nút **"Đã chặn (Bỏ chặn)"**.

---

## 4. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (IMPLEMENTATION PLAN)

### Giai đoạn 1: DTOs & Exceptions
- [ ] Tạo DTOs trong `src/modules/friends/dto/`:
  - Request: `send-friend-request.dto.ts`, `friend-query.dto.ts`, `search-user-query.dto.ts`.
  - Response: `friend-response.dto.ts`, `friendship-status-response.dto.ts`.
- [ ] Tạo Exceptions trong `src/modules/friends/exceptions/`:
  - `CannotFriendSelfException`: Không thể kết bạn với chính mình.
  - `FriendRequestAlreadyExistsException`: Đã gửi lời mời trước đó.
  - `AlreadyFriendsException`: Đã là bạn bè.
  - `UserBlockedException`: Người dùng đã bị chặn.
  - `FriendshipNotFoundException`: Không tìm thấy lời mời/quan hệ.

### Giai đoạn 2: Repository & Data Access
- [ ] Tạo `src/modules/friends/repositories/friendship.repository.ts`:
  - `findBetweenUsers(userA, userB)`: Tìm mối quan hệ 2 chiều giữa 2 user.
  - `findFriendsPaged(userId, query)`: Lấy danh sách bạn bè `ACCEPTED` kèm thông tin User Profile.
  - `findPendingRequests(userId, type)`: Lấy danh sách lời mời chờ duyệt (đến hoặc đi).

### Giai đoạn 3: Nghiệp vụ (FriendsService) & Tích hợp Notification
- [ ] Xử lý gửi lời mời, kiểm tra điều kiện chặn và tự động chấp nhận nếu cả hai cùng gửi lời mời cho nhau.
- [ ] Tích hợp [NotificationsService](file:///f:/Project/FINORA/finora_be/src/modules/notifications/notifications.service.ts): Tự động phát sinh `NotificationType.FRIEND_REQUEST` realtime qua Socket.IO.
- [ ] Cung cấp method cross-module `areFriends(userA, userB): Promise<boolean>` để các module `Feed` và `Transactions` gọi kiểm tra quyền xem bài.

### Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `src/modules/friends/friends.controller.ts` đầy đủ Swagger documentation.
- [ ] Đăng ký `FriendsModule` vào `AppModule`.
- [ ] Viết bộ Unit Tests toàn diện cho Service, Controller, Mapper.
- [ ] Build & Test (`npm run build`, `npm test`) đạt 100% PASS.
