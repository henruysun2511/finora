# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE BẢNG TIN HOẠT ĐỘNG (FEED / SOCIAL MOMENTS)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò
Module **Bảng tin hoạt động (Feed)** biến FINORA từ một ứng dụng ghi chép thu chi khô khan thành một **Mạng xã hội tài chính tích cực (Social Finance / Locket-style Moments)**:
1. **Chia sẻ khoảnh khắc chi tiêu lành mạnh**:
   - Người dùng có thể chia sẻ các giao dịch đời sống thú vị kèm hình ảnh (`photoUrl` dạng `MOMENT` hoặc `RECEIPT`): Đi uống cà phê với bạn bè, mua một cuốn sách mới, đi xem phim, hoàn thành mục tiêu tiết kiệm.
2. **Quyền riêng tư tuyệt đối (Privacy First)**:
   - **Chỉ bạn bè mới xem được**: Chỉ những người đã kết bạn thành công (`FriendshipStatus.ACCEPTED`) mới nhìn thấy bài đăng của nhau trên Feed.
   - **Tùy chọn ẩn số tiền (`amountHidden = true`)**: Người dùng thoải mái chia sẻ hình ảnh bữa ăn hay món đồ yêu thích mà không lo bị lộ số tiền cụ thể hay đánh giá về khả năng chi tiêu.
   - **Mặc định là Riêng tư (`PRIVATE`)**: Mọi giao dịch tạo ra đều mặc định là `PRIVATE`, người dùng phải chủ động chọn chia sẻ (`FRIENDS`) thì mới hiển thị lên Bảng tin.

---

### 1.2. Máy trạng thái & Ràng buộc hiển thị bài đăng
Một giao dịch trong bảng `transactions` được hiển thị trên Bảng tin của User $X$ khi và chỉ khi thỏa mãn đồng thời:
1. `visibility = 'FRIENDS'`.
2. `deletedAt IS NULL`.
3. Tác giả bài đăng (`createdBy`) và User $X$ có quan hệ bạn bè đã được chấp nhận:
   $$\exists \text{ Friendship } (\text{status} = \text{'ACCEPTED'} \land ((\text{requesterId} = \text{createdBy} \land \text{addresseeId} = X) \lor (\text{requesterId} = X \land \text{addresseeId} = \text{createdBy})))$$
4. Không có quan hệ chặn (`BLOCKED`) giữa 2 người.

---

## 2. DANH SÁCH CHỨC NĂNG (FEATURE LIST)

### 📸 Nhóm 1: Bảng tin khoảnh khắc (Timeline Feed)
* **Lấy danh sách bài đăng bạn bè**: Sắp xếp theo dòng thời gian mới nhất, hỗ trợ phân trang (Infinite Scroll).
* **Hiển thị thông tin thông minh**:
  - Ảnh đại diện, tên người đăng, thời gian đăng bài (ví dụ: *10 phút trước*).
  - Tên giao dịch, danh mục (Ăn uống, Mua sắm...), ghi chú, địa điểm (`locationName`).
  - Hình ảnh khoảnh khắc (`photoUrl`).
  - **Hiển thị số tiền an toàn**: Nếu `amountHidden = true` $\rightarrow$ Số tiền hiển thị dạng `***` hoặc ẩn hẳn, chỉ hiện tên món đồ.
* **Lọc bảng tin theo bạn bè**: Xem riêng bài đăng của một người bạn cụ thể.

### 🔒 Nhóm 2: Quyền riêng tư & Quản lý bài đăng (Post Privacy)
* **Chuyển đổi trạng thái chia sẻ**: Bật/tắt trạng thái từ `PRIVATE` sang `FRIENDS` (Public lên Feed) hoặc gỡ khỏi Feed về lại `PRIVATE`.
* **Bật/tắt ẩn số tiền**: Toggle ẩn/hiện giá tiền bất kỳ lúc nào ngay trên bài đăng.

### ❤️ Nhóm 3: Tương tác cảm xúc (Post Reactions)
* **Thả cảm xúc**: Hỗ trợ bộ biểu tượng cảm xúc [ReactionEmoji](file:///f:/Project/FINORA/finora_be/src/common/enums/reaction-emoji.enum.ts) (`LIKE` 👍, `LOVE` ❤️, `LAUGH` 😂, `WOW` 😮, `SAD` 😢, `CLAP` 👏).
* **Đổi / Hủy cảm xúc**: Nhấn lại vào icon để gỡ bỏ reaction hoặc chọn emoji khác để đổi cảm xúc.
* **Danh sách người đã thả cảm xúc**: Xem ai đã thả emoji gì vào bài đăng.
* **Thống kê cảm xúc tổng hợp**: Tổng số lượt thả reaction và các emoji phổ biến nhất.

---

## 3. DANH SÁCH TỔNG QUÁT 5 APIS

```
[Màn hình Bảng tin Feed] ────────────► 1. GET    /api/v1/feed (Lấy timeline bài đăng bạn bè)
  ├── Nút Thả / Đổi Reaction ────────► 2. POST   /api/v1/feed/:transactionId/reactions
  ├── Nút Hủy Reaction ──────────────► 3. DELETE /api/v1/feed/:transactionId/reactions
  └── Xem danh sách người đã reaction ► 4. GET    /api/v1/feed/:transactionId/reactions

[Màn hình Quản lý / Chỉnh sửa Bài đăng]
  └── Nút "Lưu chỉnh sửa bài đăng" ──► 5. PATCH  /api/v1/feed/:transactionId (Gộp: visibility, amountHidden, note)
```

---

## 4. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `GET /api/v1/feed` — Lấy bảng tin bài đăng bạn bè

* **Mô tả nghiệp vụ**: Lấy danh sách các giao dịch được bạn bè chia sẻ công khai (`visibility = FRIENDS`). Dữ liệu đã xử lý ẩn số tiền nếu tác giả bật `amountHidden`, kèm danh sách thống kê reaction và trạng thái người gọi API đã thả reaction nào.
* **Ngữ cảnh sử dụng trên UI**: Màn hình chính của tab **"Bảng tin / Feed"** (giao diện lướt thẻ khoảnh khắc giống Locket/Instagram).
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification
* **Query Parameters (`FeedQueryDto`)**:
  | Tham số | Kiểu | Bắt buộc | Mặc định | Mô tả |
  | :--- | :--- | :---: | :---: | :--- |
  | `friendId` | UUID | Không | - | Lọc riêng bài đăng của một người bạn cụ thể |
  | `page` | Number | Không | `1` | Trang hiện tại (tối thiểu 1) |
  | `limit` | Number | Không | `10` | Số lượng bài đăng trên 1 trang (1 - 30) |

#### Logic xử lý Step-by-Step
1. Lấy danh sách tất cả bạn bè hợp lệ của `currentUserId`:
   - Truy vấn bảng `friendships` với điều kiện `(requesterId = :currentUserId OR addresseeId = :currentUserId) AND status = 'ACCEPTED'`.
   - Thu được danh sách các `friendUserId`. Thêm chính `currentUserId` vào danh sách nếu muốn người dùng nhìn thấy cả bài đăng của chính họ trên feed.
2. Nếu query có truyền `friendId`: Kiểm tra `friendId` có nằm trong danh sách bạn bè không. Nếu không $\rightarrow$ Ném lỗi `NotFriendException` (403).
3. Xây dựng truy vấn bảng `transactions`:
   - Điều kiện: `createdBy IN (:friendUserIds) AND visibility = 'FRIENDS' AND deletedAt IS NULL`.
   - `LEFT JOIN` với bảng `users` (`creator`) để lấy `fullName`, `avatar`, `username`.
   - `LEFT JOIN` với bảng `categories` để lấy `name`, `icon`, `color`.
   - `LEFT JOIN` với bảng `post_reactions` để đếm tổng lượt reaction và kiểm tra `isReactedByMe`.
   - Sắp xếp: `transactionDate DESC, createdAt DESC`.
   - Phân trang: `.skip((page - 1) * limit).take(limit)`.
4. Xử lý bảo mật số tiền (`amountHidden`):
   - Duyệt qua từng bài đăng: Nếu `post.amountHidden = true` VÀ `post.createdBy !== currentUserId` $\rightarrow$ Gán `amount = null` trong DTO trả về, cờ `isAmountHidden = true`.
5. Trả về `PaginatedResponse<FeedPostResponseDto>`.

#### Output Specification (HTTP 200 OK)
```json
{
  "items": [
    {
      "id": "tx-1234-uuid",
      "author": {
        "id": "u-minh-uuid",
        "fullName": "Hoàng Văn Minh",
        "username": "hoangminh",
        "avatar": "https://cdn.finora.app/avatars/minh.jpg"
      },
      "name": "Cà phê sáng cuối tuần",
      "category": {
        "id": "cat-coffee-uuid",
        "name": "Cà phê & Đồ uống",
        "icon": "coffee",
        "color": "#8B5A2B"
      },
      "amount": null,
      "currency": "VND",
      "isAmountHidden": true,
      "note": "Gặp lại mấy đứa bạn cấp 3 vui quá",
      "photoUrl": "https://cdn.finora.app/moments/coffee_morning.jpg",
      "photoType": "MOMENT",
      "locationName": "The Coffee House - Trần Duy Hưng",
      "transactionDate": "2026-10-18T08:30:00.000Z",
      "reactionsCount": 5,
      "topReactions": ["LIKE", "LOVE"],
      "myReaction": "LOVE"
    }
  ],
  "pagination": {
    "total": 1,
    "page": 1,
    "limit": 10,
    "totalPages": 1
  }
}
```

---

### API 2: `POST /api/v1/feed/:transactionId/reactions` — Thả hoặc Đổi Reaction

* **Mô tả nghiệp vụ**: Người dùng thả biểu tượng cảm xúc (Emoji) vào bài đăng của bạn bè. Nếu đã từng thả emoji khác trước đó, hệ thống sẽ tự động cập nhật sang emoji mới.
* **Ngữ cảnh sử dụng trên UI**: Thanh chọn emoji nhanh (❤️, 👍, 😂, 😮, 😢, 👏) xuất hiện dưới mỗi bài đăng trên Feed.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Người dùng phải là bạn bè của tác giả bài đăng.

#### Input Specification (`AddPostReactionDto`)
```json
{
  "emoji": "LOVE"
}
```

#### Logic xử lý Step-by-Step
1. Kiểm tra bài đăng `transactionId`:
   - Phải tồn tại và có `visibility = 'FRIENDS'`. Nếu không $\rightarrow$ Ném `PostNotFoundException` (404).
2. Kiểm tra quan hệ bạn bè: Người gọi API và tác giả bài đăng phải là bạn bè (`ACCEPTED`) hoặc chính là tác giả bài đăng. Nếu không $\rightarrow$ Ném `PostAccessDeniedException` (403).
3. Kiểm tra xem người dùng đã từng thả reaction vào bài này chưa (`post_reactions` có unique key `[transactionId, userId]`):
   - **Nếu đã có**: Cập nhật `reaction.emoji = dto.emoji`, lưu lại.
   - **Nếu chưa có**: Tạo mới bản ghi `PostReaction` với `transactionId`, `userId`, `emoji`.
4. **Bắn thông báo Realtime**:
   - Nếu người thả reaction không phải là chính tác giả:
     - Gọi `NotificationsService.createNotification`:
       - `userId`: `transaction.createdBy`.
       - `type`: `NotificationType.POST_REACTED`.
       - `title`: `"${currentUser.fullName} đã bày tỏ cảm xúc về bài đăng của bạn"`.
       - `relatedEntityType`: `'POST'`.
       - `relatedEntityId`: `transaction.id`.
5. Trả về `{ "success": true, "emoji": "LOVE" }` (HTTP 200 OK).

---

### API 3: `DELETE /api/v1/feed/:transactionId/reactions` — Gỡ bỏ Reaction

* **Mô tả nghiệp vụ**: Cho phép người dùng thu hồi (gỡ bỏ) cảm xúc đã thả trước đó trên bài đăng.
* **Ngữ cảnh sử dụng trên UI**: Người dùng nhấn lại vào emoji mình đã chọn để hủy thả cảm xúc.
* **Logic xử lý**:
  1. Tìm bản ghi reaction theo `transactionId` và `currentUserId`.
  2. Nếu không tìm thấy $\rightarrow$ Ném `ReactionNotFoundException` (404).
  3. Xóa bản ghi khỏi bảng `post_reactions`.
  4. Trả về `{ "success": true, "message": "Đã gỡ bỏ cảm xúc" }` (HTTP 200 OK).

---

### API 4: `GET /api/v1/feed/:transactionId/reactions` — Danh sách người đã thả reaction

* **Mô tả nghiệp vụ**: Lấy danh sách đầy đủ những bạn bè đã thả reaction vào bài đăng, hiển thị rõ ai thả emoji nào.
* **Ngữ cảnh sử dụng trên UI**: Khi bấm vào số lượng reaction (ví dụ: *"5 người khác..."*) để mở modal danh sách người tương tác.
* **Output Specification (HTTP 200 OK)**:
```json
[
  {
    "userId": "u-an-uuid",
    "fullName": "Nguyễn Thị An",
    "avatar": "https://cdn.finora.app/avatars/an.jpg",
    "emoji": "LOVE",
    "createdAt": "2026-10-18T09:00:00.000Z"
  }
]
```

---

### API 5: `PATCH /api/v1/feed/:transactionId` — Chỉnh sửa bài đăng & Cài đặt hiển thị

* **Mô tả nghiệp vụ**: Cho phép tác giả cập nhật linh hoạt các thuộc tính hiển thị của bài đăng trong **chỉ 1 request duy nhất**:
  - Gỡ bài khỏi Feed (`visibility: PRIVATE`) hoặc chia sẻ lên Feed (`visibility: FRIENDS`).
  - Bật/tắt ẩn số tiền (`amountHidden: true/false`).
  - Sửa lại dòng trạng thái / caption (`note`).
* **Ngữ cảnh sử dụng trên UI**:
  - Gạt nhanh công tắc *"Ẩn số tiền"* ngay trên bài viết Feed.
  - Hoặc mở Modal *"Chỉnh sửa bài đăng"* để sửa caption và chế độ chia sẻ.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`). Chỉ tác giả của giao dịch (`transaction.createdBy === currentUserId`) mới có quyền chỉnh sửa.

#### Input Specification (`UpdateFeedPostDto`)
```json
{
  "visibility": "FRIENDS",
  "amountHidden": true,
  "note": "Cà phê sáng cùng hội bạn thân (đã cập nhật caption)"
}
```
> **Ghi chú**: Tất cả các trường trên đều là **tùy chọn (Optional)**. Frontend muốn cập nhật trường nào thì chỉ cần gửi trường đó lên.

#### Logic xử lý Step-by-Step
1. Tìm giao dịch theo `transactionId`. Nếu không tìm thấy $\rightarrow$ Ném `TransactionNotFoundException` (404).
2. Kiểm tra quyền sở hữu: `transaction.createdBy === currentUserId`. Nếu không $\rightarrow$ Ném `ForbiddenException` (403).
3. Nếu có truyền `visibility`: Cập nhật `transaction.visibility = dto.visibility`.
   - Nếu chuyển từ `PRIVATE` sang `FRIENDS`: Gửi thông báo realtime `FRIEND_TRANSACTION_POSTED` cho bạn bè.
4. Nếu có truyền `amountHidden`: Cập nhật `transaction.amountHidden = dto.amountHidden`.
5. Nếu có truyền `note`: Cập nhật `transaction.note = dto.note`.
6. Lưu bản ghi vào DB.
7. Trả về thông tin cập nhật:
```json
{
  "id": "tx-1234-uuid",
  "visibility": "FRIENDS",
  "amountHidden": true,
  "note": "Cà phê sáng cùng hội bạn thân (đã cập nhật caption)",
  "updatedAt": "2026-10-18T18:35:00.000Z"
}
```

---

## 5. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `PostNotFoundException` | 404 | *"Không tìm thấy bài đăng trên bảng tin"* | Giao dịch không tồn tại hoặc là PRIVATE |
| `PostAccessDeniedException` | 403 | *"Bạn không có quyền xem hoặc tương tác với bài đăng này"* | Chưa kết bạn với tác giả bài đăng |
| `ReactionNotFoundException` | 404 | *"Bạn chưa bày tỏ cảm xúc về bài đăng này"* | Gỡ reaction khi chưa từng thả |
| `NotFriendException` | 403 | *"Người dùng này không nằm trong danh sách bạn bè của bạn"* | Lọc feed theo 1 người lạ |

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### 📋 Giai đoạn 1: DTOs, Mappers & Exceptions
- [ ] Tạo exceptions: `feed.exception.ts`.
- [ ] Tạo DTOs:
  - Request: `feed-query.dto.ts`, `add-post-reaction.dto.ts`, `update-feed-post.dto.ts`.
  - Response: `feed-post-response.dto.ts`, `post-reaction-response.dto.ts`.
- [ ] Tạo `FeedMapper`: Xử lý ánh xạ DTO, tính toán thống kê reactions và ẩn trường `amount` nếu `amountHidden = true`.

### 📋 Giai đoạn 2: Repositories & Data Access Layer
- [ ] Tạo `PostReactionRepository`:
  - `findByPostAndUser(transactionId, userId)`.
  - `findReactionsByPostId(transactionId)`.
  - `countByPostId(transactionId)`.
- [ ] Bổ sung Query trong `TransactionRepository`:
  - `findFriendsFeed(friendUserIds, query)`: Truy vấn tối ưu bài đăng `visibility = 'FRIENDS'` kèm thông tin creator và reactions.

### 📋 Giai đoạn 3: Nghiệp vụ (FeedService) & Tích hợp Notification
- [ ] Triển khai `FeedService`:
  - `getFeed(userId, query)`: Lấy bài đăng của bạn bè.
  - `addReaction(userId, transactionId, emoji)`: Thả reaction và bắn notification `POST_REACTED`.
  - `removeReaction(userId, transactionId)`: Gỡ reaction.
  - `updatePost(userId, transactionId, dto)`: Cập nhật đồng thời visibility, amountHidden, note.

### 📋 Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `FeedController` với prefix `/api/v1/feed`, `@UseGuards(JwtAuthGuard)`.
- [ ] Viết bộ Unit Test cho Service và Controller đạt độ phủ $> 90\%$.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
