# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE NHẮN TIN TRỰC TIẾP (DIRECT MESSAGES / CHAT)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò
Module **Nhắn tin trực tiếp (Direct Messages - DM)** là kênh liên lạc riêng tư và cộng tác thời gian thực giữa những người dùng trong FINORA:
1. **Trao đổi tài chính riêng tư**:
   - Nhắc nợ nhẹ nhàng, gửi số tài khoản, trao đổi chi tiết về các khoản tiền ăn uống, du lịch chung.
2. **Cơ chế Phản hồi Khoảnh khắc (Story / Feed Reply)**:
   - Khi người dùng lướt Bảng tin (Feed) và gửi phản hồi (Reply) về một bài đăng chi tiêu của bạn bè $\rightarrow$ Hệ thống tự động chuyển đổi phản hồi đó thành một tin nhắn trực tiếp kèm trích dẫn bài đăng gốc (`relatedTransactionId`).
3. **Thời gian thực (Realtime by Socket.IO)**:
   - Tin nhắn được gửi và nhận ngay lập tức qua kết nối WebSocket Namespace `/messages`.
   - Trạng thái chưa đọc (`isRead`) phục vụ tính toán số lượng tin mới (`unreadCount`) cho hộp thư của người nhận (tinh gọn: không phát tín hiệu "Đã xem" sang người gửi để tránh áp lực tâm lý "Seen-zone" trong các cuộc trò chuyện tài chính).
4. **Ràng buộc an toàn & Chống Spam**:
   - **Chỉ nhắn tin với bạn bè**: Chỉ 2 người đã kết bạn thành công (`FriendshipStatus.ACCEPTED`) mới được phép bắt đầu cuộc trò chuyện.
   - Chặn tin nhắn (`BLOCKED`): Nếu một bên chặn bên kia, khả năng gửi tin nhắn giữa 2 bên sẽ bị vô hiệu hóa ngay lập tức.

---

### 1.2. Cấu trúc Dữ liệu Cốt lõi
* **Bảng `direct_messages`**:
  - `senderId`: UUID người gửi.
  - `receiverId`: UUID người nhận.
  - `content`: Nội dung văn bản tin nhắn.
  - `replyToMessageId`: UUID của tin nhắn gốc đang được trả lời (Threaded Reply).
  - `relatedTransactionId`: UUID của bài đăng/giao dịch được đính kèm (nếu là Story Reply).
  - `isRead`: Trạng thái người nhận đã xem hay chưa (dùng tính số tin chưa đọc trên hộp thư).
* **Bảng `message_reactions`**:
  - `messageId`: UUID tin nhắn.
  - `userId`: UUID người thả reaction.
  - `emoji`: [ReactionEmoji](file:///f:/Project/FINORA/finora_be/src/common/enums/reaction-emoji.enum.ts) (`LIKE`, `LOVE`, `LAUGH`, `WOW`, `SAD`, `CLAP`).

---

## 2. DANH SÁCH CHỨC NĂNG (FEATURE LIST)

### 💬 Nhóm 1: Nhắn tin thời gian thực (Realtime Messaging)
* **Gửi & Nhận tin nhắn tức thì**: Nhắn tin qua lại 1-1 với độ trễ cực thấp qua Socket.IO.
* **Đính kèm bài đăng chi tiêu (`relatedTransactionId`)**: Trích dẫn giao dịch kèm ảnh và tên món đồ vào khung chat.
* **Trả lời tin nhắn cụ thể (`replyToMessageId`)**: Hiển thị tin nhắn được trích dẫn (Quote Reply).
* **Đánh dấu đã đọc trong hộp thư (`Unread Badge Clearance`)**: Khi mở khung chat, tự động dọn sạch chấm đỏ thông báo tin nhắn chưa đọc của người nhận.
* **Thu hồi tin nhắn (`Recall / Delete`)**: Cho phép người gửi xóa tin nhắn trong vòng thời gian quy định.

### ❤️ Nhóm 2: Tương tác cảm xúc trên tin nhắn (Message Reactions)
* **Thả biểu tượng cảm xúc vào tin nhắn**: Thả tim, haha, vỗ tay trực tiếp lên từng bong bóng chat.
* **Gỡ hoặc đổi cảm xúc**: Nhấn lại để hủy reaction hoặc đổi sang emoji khác.

### 📬 Nhóm 3: Quản lý Hộp thư & Cuộc trò chuyện (Conversations & Inbox)
* **Danh sách cuộc trò chuyện gần nhất**: Hiển thị avatar, tên bạn bè, tin nhắn cuối cùng, thời gian, số lượng tin nhắn chưa đọc.
* **Tìm kiếm hội thoại**: Tìm kiếm theo tên hoặc username bạn bè trong danh sách trò chuyện.

---

## 3. DANH SÁCH TỔNG QUÁT 7 APIS

```
[Màn hình Hộp thư đến / Inbox] ──────► 1. GET    /api/v1/messages/conversations (Danh sách cuộc trò chuyện)
                                           │
[Màn hình Khung chat với Bạn bè] ────► 2. GET    /api/v1/messages/:friendId (Lịch sử tin nhắn 2 người)
  ├── Nút Gửi tin nhắn / Reply Story ─► 3. POST   /api/v1/messages (Gửi tin nhắn mới)
  ├── Đánh dấu đã đọc cuộc trò chuyện ─► 4. PATCH  /api/v1/messages/:friendId/read
  ├── Nút Thu hồi / Xóa tin nhắn ─────► 5. DELETE /api/v1/messages/:id
  ├── Thả Emoji vào tin nhắn ─────────► 6. POST   /api/v1/messages/:id/reactions
  └── Gỡ Emoji khỏi tin nhắn ─────────► 7. DELETE /api/v1/messages/:id/reactions
```

---

## 4. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `GET /api/v1/messages/conversations` — Danh sách cuộc trò chuyện gần nhất

* **Mô tả nghiệp vụ**: Lấy danh sách hộp thư các cuộc trò chuyện gần đây của người dùng, sắp xếp theo thời gian tin nhắn mới nhất. Kèm thông tin đối tác chat, nội dung tin nhắn cuối cùng và số lượng tin chưa đọc.
* **Ngữ cảnh sử dụng trên UI**: Màn hình **"Tin nhắn"** chính.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Output Specification (HTTP 200 OK)
```json
[
  {
    "friend": {
      "id": "u-an-uuid",
      "fullName": "Nguyễn Thị An",
      "username": "nguyenan",
      "avatar": "https://cdn.finora.app/avatars/an.jpg"
    },
    "lastMessage": {
      "id": "msg-999-uuid",
      "senderId": "u-an-uuid",
      "content": "Quán này ở đâu thế bạn?",
      "createdAt": "2026-10-18T10:30:00.000Z",
      "isRead": false
    },
    "unreadCount": 2
  }
]
```

---

### API 2: `GET /api/v1/messages/:friendId` — Lấy lịch sử tin nhắn với một người bạn

* **Mô tả nghiệp vụ**: Lấy toàn bộ lịch sử trò chuyện giữa người gọi API và `friendId`. Hỗ trợ phân trang cuộn ngược (Cursor Pagination hoặc Page).
* **Ngữ cảnh sử dụng trên UI**: Khi bấm vào một cuộc trò chuyện để mở khung chat.
* **Xác thực & Quyền**: Chỉ người trong cuộc mới có quyền xem.

#### Input Specification
* **Query Parameters (`MessageHistoryQueryDto`)**:
  - `page`: Number (Mặc định: `1`).
  - `limit`: Number (Mặc định: `30`, tối đa `50`).
  - `before`: UUID tin nhắn mốc để cuộn trang ngược (nếu dùng Cursor).

#### Output Specification (HTTP 200 OK)
```json
{
  "items": [
    {
      "id": "msg-002-uuid",
      "senderId": "u-minh-uuid",
      "receiverId": "u-an-uuid",
      "content": "Ở phố đi bộ Hồ Gươm đó An!",
      "replyToMessage": {
        "id": "msg-001-uuid",
        "senderName": "Nguyễn Thị An",
        "content": "Quán này ở đâu thế bạn?"
      },
      "relatedTransaction": {
        "id": "tx-coffee-uuid",
        "name": "Cà phê sáng",
        "photoUrl": "https://cdn.finora.app/moments/coffee.jpg"
      },
      "isRead": true,
      "reactions": [
        {
          "userId": "u-an-uuid",
          "emoji": "LOVE"
        }
      ],
      "createdAt": "2026-10-18T10:32:00.000Z"
    }
  ],
  "pagination": {
    "total": 45,
    "page": 1,
    "limit": 30
  }
}
```

---

### API 3: `POST /api/v1/messages` — Gửi tin nhắn mới (Hoặc Reply Story)

* **Mô tả nghiệp vụ**: Gửi một tin nhắn mới đến bạn bè. Hỗ trợ kèm trích dẫn tin nhắn cũ (`replyToMessageId`) hoặc bài đăng khoảnh khắc chi tiêu (`relatedTransactionId`).
* **Ngữ cảnh sử dụng trên UI**:
  - Gõ vào ô chat và bấm nút Gửi.
  - Hoặc khi đang xem Story/Feed của bạn bè, gõ vào ô *"Gửi tin nhắn phản hồi..."*.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Hai người phải là bạn bè (`ACCEPTED`) và không bị chặn.

#### Input Specification (`SendMessageDto`)
```json
{
  "receiverId": "u-an-uuid",
  "content": "Quán này ở đâu thế bạn?",
  "replyToMessageId": null,
  "relatedTransactionId": "tx-coffee-uuid"
}
```

#### Ràng buộc Validation
* `content`: Chuỗi văn bản, không được để trống, tối đa 2000 ký tự.
* `receiverId`: UUID bắt buộc, không được là chính mình.
* `replyToMessageId`: UUID tùy chọn.
* `relatedTransactionId`: UUID tùy chọn.

#### Logic xử lý Step-by-Step
1. Kiểm tra `receiverId !== currentUserId`. Nếu trùng $\rightarrow$ Ném `BadRequestException` (400).
2. Kiểm tra quan hệ bạn bè qua `FriendsService.areFriends(currentUserId, receiverId)`:
   - Nếu chưa kết bạn $\rightarrow$ Ném lỗi `CannotMessageNonFriendException` (403): *"Bạn chỉ có thể gửi tin nhắn cho người đã kết bạn"*.
   - Nếu bị chặn $\rightarrow$ Ném lỗi `UserBlockedException` (403).
3. Nếu có `relatedTransactionId`: Kiểm tra giao dịch có tồn tại và thuộc quyền tác giả `receiverId` (hoặc `currentUserId`) không.
4. Lưu bản ghi vào bảng `direct_messages`.
5. **Phát sóng Realtime qua Socket.IO**:
   - Gửi sự kiện `message:received` vào room cá nhân của người nhận: `user:${receiverId}`.
   - Gửi sự kiện `message:sent` xác nhận cho người gửi.
6. **Bắn thông báo (nếu người nhận không ở trong phòng chat)**:
   - Gọi `NotificationsService.createNotification`:
     - `userId`: `receiverId`.
     - `type`: `NotificationType.NEW_DIRECT_MESSAGE`.
     - `title`: `"${currentUser.fullName} đã gửi tin nhắn cho bạn"`.
     - `body`: `content`.
     - `relatedEntityType`: `'DIRECT_MESSAGE'`.
     - `relatedEntityId`: `savedMessage.id`.
7. Trả về `MessageResponseDto` (HTTP 201 Created).

---

### API 4: `PATCH /api/v1/messages/:friendId/read` — Đánh dấu cuộc trò chuyện đã đọc (Reset Unread Badge)

* **Mô tả nghiệp vụ**: Khi người dùng mở cuộc trò chuyện với `friendId`, tất cả các tin nhắn chưa đọc mà `friendId` gửi đến người dùng này sẽ được cập nhật sang `isRead = true` để xóa số lượng tin chưa đọc trên hộp thư đến của chính người dùng.
* **Thiết kế tinh gọn**: Không phát sóng sự kiện Realtime "Seen" sang cho đối phương nhằm tránh áp lực tâm lý ("Seen-zone") trong giao tiếp tài chính và giảm tải lưu lượng WebSocket.
* **Logic xử lý**:
  1. Cập nhật hàng loạt: `UPDATE direct_messages SET is_read = true WHERE sender_id = :friendId AND receiver_id = :currentUserId AND is_read = false`.
  2. Trả về `{ "success": true, "markedCount": affected }` (HTTP 200 OK).

---

### API 5: `DELETE /api/v1/messages/:id` — Thu hồi tin nhắn

* **Mô tả nghiệp vụ**: Cho phép người gửi thu hồi một tin nhắn đã gửi.
* **Ràng buộc nghiệp vụ**:
  - Chỉ người gửi (`senderId === currentUserId`) mới có quyền thu hồi.
  - Giới hạn thời gian thu hồi: Chỉ cho phép thu hồi trong vòng **15 phút** kể từ thời điểm gửi. Quá thời gian này $\rightarrow$ Ném `MessageRecallTimeoutException` (400): *"Tin nhắn gửi quá 15 phút không thể thu hồi"*.
* **Logic xử lý**:
  1. Kiểm tra tin nhắn và quyền sở hữu.
  2. Xóa mềm tin nhắn: `directMessageRepo.softDelete(id)`.
  3. Bắn sự kiện Socket `message:recalled` cho cả 2 bên.
  4. Trả về `{ "success": true, "message": "Đã thu hồi tin nhắn" }` (HTTP 200 OK).

---

### API 6: `POST /api/v1/messages/:id/reactions` — Thả cảm xúc vào tin nhắn

* **Mô tả nghiệp vụ**: Thả emoji (❤️, 😂, 👍...) vào một tin nhắn cụ thể trong cuộc trò chuyện.
* **Input Specification**: `{ "emoji": "LOVE" }`.
* **Logic xử lý**:
  1. Kiểm tra tin nhắn tồn tại và người dùng là 1 trong 2 người tham gia cuộc trò chuyện.
  2. Thêm hoặc cập nhật bản ghi trong bảng `message_reactions`.
  3. Bắn sự kiện Socket `message:reaction_updated` cho đối tác.
  4. Trả về `{ "success": true, "emoji": "LOVE" }` (HTTP 200 OK).

---

### API 7: `DELETE /api/v1/messages/:id/reactions` — Gỡ bỏ cảm xúc trên tin nhắn

* **Mô tả nghiệp vụ**: Gỡ emoji đã thả khỏi tin nhắn.
* **Logic xử lý**: Xóa bản ghi trong `message_reactions` của `currentUserId` trên tin nhắn `id`.

---

## 5. ĐẶC TẢ SOCKET.IO GATEWAY (`/messages` NAMESPACE)

Cổng Socket.IO phục vụ chat thời gian thực:
* **Namespace**: `/messages`
* **Xác thực**: JWT handshake token qua `client.handshake.auth.token`.
* **Phòng phòng chat (Rooms)**:
  - Khi kết nối: Client tự động join room cá nhân `user:${userId}`.
* **Bảng danh sách Sự kiện Socket (Socket Events)**:

| Hướng (Direction) | Tên Sự kiện (Event Name) | Payload | Mục đích |
| :--- | :--- | :--- | :--- |
| **Client $\rightarrow$ Server** | `message:send` | `{ receiverId, content, replyToMessageId, relatedTransactionId }` | Gửi tin nhắn qua Socket |
| **Server $\rightarrow$ Client** | `message:received` | `MessageResponseDto` | Nhận tin nhắn mới tức thì |
| **Server $\rightarrow$ Client** | `message:recalled`| `{ messageId }` | Xóa tin nhắn bị thu hồi khỏi màn hình |

---

## 6. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `CannotMessageNonFriendException` | 403 | *"Bạn chỉ có thể gửi tin nhắn cho người đã kết bạn"* | Nhắn tin cho người lạ |
| `MessageNotFoundException` | 404 | *"Không tìm thấy tin nhắn"* | Tin nhắn không tồn tại hoặc đã xóa |
| `MessageRecallTimeoutException` | 400 | *"Không thể thu hồi tin nhắn đã gửi quá 15 phút"* | Thu hồi tin nhắn cũ |
| `UserBlockedException` | 403 | *"Không thể gửi tin nhắn do quan hệ bị chặn"* | Người dùng bị chặn |

---

## 7. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### 📋 Giai đoạn 1: DTOs, Mappers & Exceptions
- [ ] Tạo exceptions: `message.exception.ts`.
- [ ] Tạo DTOs:
  - Request: `send-message.dto.ts`, `message-history-query.dto.ts`, `add-message-reaction.dto.ts`.
  - Response: `message-response.dto.ts`, `conversation-response.dto.ts`.
- [ ] Tạo `MessageMapper`: Ánh xạ tin nhắn kèm trích dẫn `replyToMessage` và `relatedTransaction`.

### 📋 Giai đoạn 2: Repositories & Data Access Layer
- [ ] `DirectMessageRepository`:
  - `findHistory(userA, userB, query)`.
  - `findRecentConversations(userId)`.
  - `markAllAsRead(senderId, receiverId)`.
- [ ] `MessageReactionRepository`:
  - `upsertReaction(messageId, userId, emoji)`.
  - `deleteReaction(messageId, userId)`.

### 📋 Giai đoạn 3: WebSocket Gateway & Service Layer
- [ ] Tạo `MessagesGateway` (`@WebSocketGateway({ namespace: '/messages' })`).
- [ ] Triển khai `MessagesService`:
  - `sendMessage`: Kiểm tra bạn bè, lưu DB, bắn Socket + Push Notification `NEW_DIRECT_MESSAGE`.
  - `getConversations`: Lấy danh sách hộp thư.
  - `getHistory`: Lấy tin nhắn phân trang.
  - `recallMessage`: Kiểm tra 15 phút, xóa mềm và phát sóng `message:recalled`.

### 📋 Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `MessagesController` với prefix `/api/v1/messages`.
- [ ] Viết bộ Unit Test cho Service, Controller và Gateway.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
